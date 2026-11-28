package com.passagevpn.backup;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.passagevpn.api.admin.BackupInfo;
import com.passagevpn.api.admin.RestoreResult;
import com.passagevpn.audit.AuditLogService;
import com.passagevpn.common.ApiException;
import com.passagevpn.config.PassageProperties;
import java.io.BufferedInputStream;
import java.io.BufferedOutputStream;
import java.io.IOException;
import java.io.InputStream;
import java.io.OutputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.StandardCopyOption;
import java.time.Instant;
import java.time.ZoneOffset;
import java.time.format.DateTimeFormatter;
import java.util.ArrayList;
import java.util.Comparator;
import java.util.List;
import java.util.Map;
import java.util.regex.Pattern;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;
import java.util.zip.ZipOutputStream;
import lombok.extern.slf4j.Slf4j;
import org.springframework.stereotype.Service;

/**
 * Creates, lists, imports and restores file-only backup archives (PKI, config, CCD and a manifest).
 * The PostgreSQL database is managed separately with {@code pg_dump}/{@code pg_restore}; see
 * docs/operations.md.
 */
@Slf4j
@Service
public class BackupService {

  private static final String MANIFEST_FILE = "manifest.json";
  private static final DateTimeFormatter STAMP =
      DateTimeFormatter.ofPattern("yyyyMMdd-HHmmss").withZone(ZoneOffset.UTC);
  private static final Pattern BACKUP_NAME = Pattern.compile("^[A-Za-z0-9._-]+\\.zip$");

  private final PassageProperties properties;
  private final AuditLogService auditLogService;
  private final ObjectMapper objectMapper;

  public BackupService(
      PassageProperties properties, AuditLogService auditLogService, ObjectMapper objectMapper) {
    this.properties = properties;
    this.auditLogService = auditLogService;
    this.objectMapper = objectMapper;
  }

  /** Creates a file-only backup archive and returns its metadata. */
  public synchronized BackupInfo createBackup() {
    Path dir = backupsDir();
    try {
      Files.createDirectories(dir);
    } catch (IOException e) {
      throw ApiException.internal("backup_io", "Cannot create backup directory: " + e.getMessage());
    }
    String name = "passage-backup-" + STAMP.format(Instant.now()) + ".zip";
    Path target = dir.resolve(name);
    Path staging = newStaging(dir, "backup-");
    try {
      copyTree(pkiDir(), staging.resolve("pki"));
      copyTree(configDir(), staging.resolve("config"));
      copyTree(ccdDir(), staging.resolve("ccd"));
      writeManifest(staging);
      zipTree(staging, target);
      log.info("Backup created: {} ({} bytes)", name, Files.size(target));
      auditLogService.record(
          "BACKUP_CREATE",
          AuditLogService.CAT_BACKUP,
          name,
          "backup",
          Map.of("size", Files.size(target)));
      return infoFor(target);
    } catch (Exception e) {
      log.warn("Backup failed: {}", e.getMessage());
      throw ApiException.internal("backup_failed", "Backup failed: " + e.getMessage());
    } finally {
      deleteRecursively(staging);
    }
  }

  public List<BackupInfo> listBackups() {
    List<BackupInfo> backups = new ArrayList<>();
    Path dir = backupsDir();
    if (!Files.isDirectory(dir)) {
      return backups;
    }
    try (var stream = Files.list(dir)) {
      stream
          .filter(p ->
              p.getFileName() != null && BACKUP_NAME.matcher(p.getFileName().toString()).matches())
          .sorted(Comparator.comparing(Path::getFileName).reversed())
          .forEach(p -> backups.add(infoFor(p)));
    } catch (IOException e) {
      throw ApiException.internal("backup_io", "Cannot list backups: " + e.getMessage());
    }
    return backups;
  }

  /** Resolves a backup file by name, rejecting path traversal and unknown files. */
  public Path resolveBackup(String name) {
    if (name == null || !BACKUP_NAME.matcher(name).matches() || name.contains("..")) {
      throw ApiException.notFound("backup_not_found", "Backup not found");
    }
    Path file = backupsDir().resolve(name).normalize();
    if (!file.startsWith(backupsDir().normalize()) || !Files.isRegularFile(file)) {
      throw ApiException.notFound("backup_not_found", "Backup not found");
    }
    return file;
  }

  /** Stores an uploaded archive after checking its ZIP entries for unsafe paths. */
  public synchronized BackupInfo importArchive(InputStream input, String originalName) {
    Path dir = backupsDir();
    try {
      Files.createDirectories(dir);
      Path temp = Files.createTempFile(dir, "import-", ".zip");
      try {
        Files.copy(input, temp, StandardCopyOption.REPLACE_EXISTING);
        validateArchiveContent(temp);
        String name = resolveImportName(originalName);
        Path target = dir.resolve(name);
        Files.move(
            temp, target, StandardCopyOption.ATOMIC_MOVE, StandardCopyOption.REPLACE_EXISTING);
        log.info("Backup imported: {} ({} bytes)", name, Files.size(target));
        auditLogService.record(
            "BACKUP_IMPORT",
            AuditLogService.CAT_BACKUP,
            name,
            "backup",
            Map.of("size", Files.size(target)));
        return infoFor(target);
      } finally {
        Files.deleteIfExists(temp);
      }
    } catch (ApiException e) {
      throw e;
    } catch (Exception e) {
      log.warn("Backup import failed: {}", e.getMessage());
      throw ApiException.internal("import_failed", "Backup import failed: " + e.getMessage());
    }
  }

  /** Restores file assets only; the PostgreSQL dump must be restored separately. */
  public RestoreResult restore(String name) {
    Path archive = resolveBackup(name);
    Path staging = newStaging(backupsDir(), "restore-");
    try {
      unzip(archive, staging);
      if (!Files.exists(staging.resolve(MANIFEST_FILE))) {
        throw ApiException.badRequest("invalid_backup", "Archive is not a valid passage backup");
      }
      replaceTree(staging.resolve("pki"), pkiDir());
      replaceTree(staging.resolve("config"), configDir());
      replaceTree(staging.resolve("ccd"), ccdDir());
      String message =
          "Restored file assets from "
              + name
              + ". Restore the PostgreSQL dump separately with pg_restore.";
      log.info("Restored backup {}", name);
      auditLogService.record(
          "BACKUP_RESTORE", AuditLogService.CAT_BACKUP, name, "backup", Map.of());
      return new RestoreResult(false, message);
    } catch (ApiException e) {
      throw e;
    } catch (Exception e) {
      log.warn("Restore failed: {}", e.getMessage());
      throw ApiException.internal("restore_failed", "Restore failed: " + e.getMessage());
    } finally {
      deleteRecursively(staging);
    }
  }

  // ---- internals ----------------------------------------------------------

  private Path backupsDir() {
    return Path.of(properties.dataDir()).resolve("backups");
  }

  private Path pkiDir() {
    return Path.of(properties.openvpn().pkiDir());
  }

  private Path configDir() {
    return Path.of(properties.openvpn().configDir());
  }

  private Path ccdDir() {
    return Path.of(properties.openvpn().ccdDir());
  }

  private static void validateArchiveContent(Path archive) throws IOException {
    Path normalizedRoot = archive.toAbsolutePath().normalize();
    boolean marker = false;
    try (InputStream fileIn = Files.newInputStream(archive);
        ZipInputStream zip = new ZipInputStream(new BufferedInputStream(fileIn))) {
      ZipEntry entry;
      while ((entry = zip.getNextEntry()) != null) {
        if (entry.isDirectory()) {
          continue;
        }
        String name = entry.getName();
        if (name.equals(MANIFEST_FILE)) {
          marker = true;
        }
        Path resolved = normalizedRoot.resolve(name).normalize();
        if (!resolved.startsWith(normalizedRoot)) {
          throw ApiException.badRequest("invalid_backup", "Archive contains an unsafe path");
        }
        zip.closeEntry();
      }
    }
    if (!marker) {
      throw ApiException.badRequest(
          "invalid_backup", "Archive is not a valid passage backup (no manifest)");
    }
  }

  private String resolveImportName(String originalName) {
    String candidate =
        originalName != null && BACKUP_NAME.matcher(originalName).matches()
            ? originalName
            : "imported-" + STAMP.format(Instant.now()) + ".zip";
    Path target = backupsDir().resolve(candidate);
    while (Files.exists(target)) {
      String base = candidate.substring(0, candidate.length() - ".zip".length());
      candidate = base + "-" + STAMP.format(Instant.now().plusSeconds(1)) + ".zip";
      target = backupsDir().resolve(candidate);
    }
    return candidate;
  }

  private void writeManifest(Path staging) throws IOException {
    Map<String, Object> manifest =
        Map.of(
            "schemaVersion",
            1,
            "createdAt",
            Instant.now().toString(),
            "brand",
            PassageProperties.BRAND_NAME,
            "db",
            "external-postgresql");
    objectMapper.writeValue(staging.resolve(MANIFEST_FILE).toFile(), manifest);
  }

  private BackupInfo infoFor(Path file) {
    try {
      Instant createdAt = Instant.ofEpochMilli(Files.getLastModifiedTime(file).toMillis());
      return new BackupInfo(file.getFileName().toString(), Files.size(file), createdAt);
    } catch (IOException e) {
      throw ApiException.internal("backup_io", "Cannot stat backup file");
    }
  }

  private static Path newStaging(Path dir, String prefix) {
    try {
      return Files.createTempDirectory(dir, prefix);
    } catch (IOException e) {
      throw ApiException.internal("backup_io", "Cannot create staging directory");
    }
  }

  private static void zipTree(Path root, Path target) throws IOException {
    try (OutputStream fileOut = Files.newOutputStream(target);
        ZipOutputStream zip = new ZipOutputStream(new BufferedOutputStream(fileOut))) {
      try (var stream = Files.walk(root)) {
        stream
            .filter(Files::isRegularFile)
            .forEach(p -> {
              String name = root.relativize(p).toString().replace('\\', '/');
              try {
                zip.putNextEntry(new ZipEntry(name));
                Files.copy(p, zip);
                zip.closeEntry();
              } catch (IOException e) {
                throw new java.io.UncheckedIOException(e);
              }
            });
      }
    }
  }

  private static void unzip(Path archive, Path target) throws IOException {
    try (InputStream fileIn = Files.newInputStream(archive);
        ZipInputStream zip = new ZipInputStream(new BufferedInputStream(fileIn))) {
      ZipEntry entry;
      while ((entry = zip.getNextEntry()) != null) {
        Path resolved = target.resolve(entry.getName()).normalize();
        if (!resolved.startsWith(target)) {
          throw ApiException.badRequest("invalid_backup", "Archive contains an unsafe path");
        }
        if (entry.isDirectory()) {
          Files.createDirectories(resolved);
        } else {
          Files.createDirectories(resolved.getParent());
          Files.copy(zip, resolved, StandardCopyOption.REPLACE_EXISTING);
          markScriptExecutable(resolved);
        }
        zip.closeEntry();
      }
    }
  }

  private static void replaceTree(Path source, Path destination) throws IOException {
    if (!Files.isDirectory(source)) {
      return;
    }
    deleteRecursively(destination);
    copyTree(source, destination);
  }

  private static void copyTree(Path source, Path destination) throws IOException {
    if (!Files.exists(source)) {
      return;
    }
    Files.createDirectories(destination);
    try (var stream = Files.walk(source)) {
      stream.forEach(p -> {
        Path target = destination.resolve(source.relativize(p).toString());
        try {
          if (Files.isDirectory(p)) {
            Files.createDirectories(target);
          } else {
            Files.createDirectories(target.getParent());
            Files.copy(p, target, StandardCopyOption.REPLACE_EXISTING);
            markScriptExecutable(target);
          }
        } catch (IOException e) {
          throw new java.io.UncheckedIOException(e);
        }
      });
    }
  }

  /** ZIP copies lose permissions; keep OpenVPN helper scripts executable. */
  private static void markScriptExecutable(Path file) {
    if (file.getFileName() == null) {
      return;
    }
    String name = file.getFileName().toString();
    if (name.endsWith(".sh") || name.endsWith(".py")) {
      file.toFile().setExecutable(true, true);
    }
  }

  private static void deleteRecursively(Path root) {
    if (root == null || !Files.exists(root)) {
      return;
    }
    try (var stream = Files.walk(root)) {
      stream.sorted(Comparator.reverseOrder()).forEach(BackupService::deleteQuietly);
    } catch (IOException e) {
      log.warn("Cannot clean up {}: {}", root, e.getMessage());
    }
  }

  private static void deleteQuietly(Path path) {
    try {
      Files.deleteIfExists(path);
    } catch (IOException e) {
      log.warn("Cannot delete {}: {}", path, e.getMessage());
    }
  }
}
