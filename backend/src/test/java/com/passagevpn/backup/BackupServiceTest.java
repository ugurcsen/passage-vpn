package com.passagevpn.backup;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.ArgumentMatchers.eq;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.verify;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.passagevpn.api.admin.BackupInfo;
import com.passagevpn.api.admin.RestoreResult;
import com.passagevpn.audit.AuditLogService;
import com.passagevpn.common.ApiException;
import com.passagevpn.config.PassageProperties;
import java.io.ByteArrayInputStream;
import java.io.InputStream;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.List;
import java.util.zip.ZipEntry;
import java.util.zip.ZipInputStream;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpStatus;

/** Tests for file-only backup archives (PostgreSQL is dumped separately). */
class BackupServiceTest {

  private Path tempDir;
  private BackupService backupService;
  private AuditLogService auditLogService;

  @BeforeEach
  void setUp() throws Exception {
    tempDir = Files.createTempDirectory("passage-backup-test");
    PassageProperties properties =
        new PassageProperties(
            tempDir.toString(),
            "secret",
            null,
            null,
            null,
            new PassageProperties.OpenVpn(
                "openvpn",
                7505,
                "localhost",
                tempDir.resolve("pki").toString(),
                tempDir.resolve("ccd").toString(),
                tempDir.resolve("config").toString(),
                tempDir.resolve("config").resolve("scripts").toString(),
                "./openvpn/scripts",
                "http://backend:8080",
                "easyrsa",
                tempDir.resolve("logs").toString(),
                "mgmt-pass",
                730,
                1194,
                1194,
                1195,
                1195));
    Files.createDirectories(tempDir.resolve("pki"));
    Files.createDirectories(tempDir.resolve("ccd"));
    Files.createDirectories(tempDir.resolve("config"));
    Files.writeString(tempDir.resolve("pki/ca.crt"), "TEST CA");
    Files.writeString(tempDir.resolve("ccd/user1"), "ifconfig-push 10.8.0.2 255.255.255.0");
    Files.writeString(tempDir.resolve("config/daemon-0.conf"), "port 1194");
    auditLogService = mock(AuditLogService.class);
    backupService = new BackupService(properties, auditLogService, new ObjectMapper());
  }

  @Test
  void createBackupStoresManifestPkiConfigAndCcd() throws Exception {
    BackupInfo info = backupService.createBackup();

    assertThat(info.name()).startsWith("passage-backup-").endsWith(".zip");
    Path archive = tempDir.resolve("backups").resolve(info.name());
    assertThat(archive).exists();
    List<String> entries = entries(archive);
    assertThat(entries)
        .contains("manifest.json", "pki/ca.crt", "ccd/user1", "config/daemon-0.conf");
    assertThat(entries).doesNotContain("passage.db");
    verify(auditLogService)
        .record(eq("BACKUP_CREATE"), eq(AuditLogService.CAT_BACKUP), any(), any(), any());
  }

  @Test
  void restoreRevertsFileAssets() throws Exception {
    BackupInfo info = backupService.createBackup();

    Files.writeString(tempDir.resolve("config/daemon-0.conf"), "port 9999");
    RestoreResult result = backupService.restore(info.name());

    assertThat(result.restartRequired()).isFalse();
    assertThat(result.message()).contains("pg_restore");
    assertThat(Files.readString(tempDir.resolve("config/daemon-0.conf"))).isEqualTo("port 1194");
    verify(auditLogService)
        .record(eq("BACKUP_RESTORE"), eq(AuditLogService.CAT_BACKUP), any(), any(), any());
  }

  @Test
  void restoreKeepsHelperScriptsExecutable() throws Exception {
    Path script = tempDir.resolve("config/scripts/client-connect.sh");
    Files.createDirectories(script.getParent());
    Files.writeString(script, "#!/bin/sh\necho hi\n");
    script.toFile().setExecutable(true, true);

    BackupInfo info = backupService.createBackup();

    script.toFile().setExecutable(false, true);
    backupService.restore(info.name());

    assertThat(script).exists();
    assertThat(script.toFile().canExecute()).isTrue();
  }

  @Test
  void resolveBackupRejectsTraversal() {
    assertThatThrownBy(() -> backupService.resolveBackup("../secret.zip"))
        .isInstanceOf(ApiException.class)
        .extracting(e -> ((ApiException) e).getStatus())
        .isEqualTo(HttpStatus.NOT_FOUND);
  }

  @Test
  void importArchiveAcceptsValidArchiveAndKeepsName() throws Exception {
    BackupInfo original = backupService.createBackup();
    byte[] bytes = Files.readAllBytes(tempDir.resolve("backups").resolve(original.name()));

    BackupInfo imported =
        backupService.importArchive(new ByteArrayInputStream(bytes), "restored-copy.zip");

    assertThat(imported.name()).isEqualTo("restored-copy.zip");
    assertThat(tempDir.resolve("backups").resolve(imported.name())).exists();
    assertThat(backupService.listBackups()).hasSize(2);
    verify(auditLogService)
        .record(eq("BACKUP_IMPORT"), eq(AuditLogService.CAT_BACKUP), any(), any(), any());
  }

  @Test
  void importArchiveResolvesCollisionWithSuffix() throws Exception {
    BackupInfo original = backupService.createBackup();
    byte[] bytes = Files.readAllBytes(tempDir.resolve("backups").resolve(original.name()));

    BackupInfo imported =
        backupService.importArchive(new ByteArrayInputStream(bytes), original.name());

    assertThat(imported.name()).startsWith("passage-backup-").endsWith(".zip");
    assertThat(imported.name()).isNotEqualTo(original.name());
  }

  private static List<String> entries(Path archive) throws Exception {
    List<String> names = new java.util.ArrayList<>();
    try (InputStream in = Files.newInputStream(archive);
        ZipInputStream zip = new ZipInputStream(in)) {
      ZipEntry entry;
      while ((entry = zip.getNextEntry()) != null) {
        if (!entry.isDirectory()) {
          names.add(entry.getName());
        }
      }
    }
    return names;
  }
}
