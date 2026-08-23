package com.passagevpn.system;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.passagevpn.api.admin.UpdateStatusDto;
import com.passagevpn.config.PassageProperties;
import java.io.IOException;
import java.net.URI;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import java.time.Duration;
import java.time.Instant;
import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.stereotype.Service;

/**
 * Compares the running panel version against the latest GitHub release and reports whether an
 * update is available. Purely informational: the panel never applies updates itself; admins follow
 * the documented manual upgrade steps.
 *
 * <p>The running version is resolved in order: {@code passage.update.current-version} (injected at
 * image build time by CI), then the jar manifest's {@code Implementation-Version}. When neither is
 * a real release version (dev/SNAPSHOT builds) the status stays {@code UNKNOWN}.
 *
 * <p>The GitHub lookup is cached for {@link #CACHE_TTL} to stay well within unauthenticated rate
 * limits. Failures never throw: callers always receive a status DTO.
 */
@Service
public class UpdateCheckService {

  private static final Logger log = LoggerFactory.getLogger(UpdateCheckService.class);

  private static final Duration CACHE_TTL = Duration.ofHours(6);

  /** Minimum delay between failed attempts so an unreachable GitHub is not hammered. */
  private static final Duration RETRY_BACKOFF = Duration.ofMinutes(5);

  private static final Duration HTTP_TIMEOUT = Duration.ofSeconds(5);
  private static final String FALLBACK_VERSION = "0.1.0-SNAPSHOT";

  private final PassageProperties properties;
  private final HttpClient httpClient;
  private final ObjectMapper objectMapper;

  // Cached lookup result; all access is guarded by this monitor.
  private String latestVersion;
  private String releaseUrl;
  private Instant publishedAt;
  private Instant lastSuccessAt;
  private Instant lastAttemptAt;

  @org.springframework.beans.factory.annotation.Autowired
  public UpdateCheckService(PassageProperties properties, ObjectMapper objectMapper) {
    this(properties, objectMapper, HttpClient.newBuilder().connectTimeout(HTTP_TIMEOUT).build());
  }

  /** Test-visible constructor allowing a stubbed HTTP client. */
  UpdateCheckService(
      PassageProperties properties, ObjectMapper objectMapper, HttpClient httpClient) {
    this.properties = properties;
    this.objectMapper = objectMapper;
    this.httpClient = httpClient;
  }

  /**
   * Returns the current update status, refreshing the cached GitHub lookup when it is stale (or
   * when {@code force} is set).
   */
  public synchronized UpdateStatusDto check(boolean force) {
    Instant now = Instant.now();
    boolean cacheFresh = lastSuccessAt != null && lastSuccessAt.isAfter(now.minus(CACHE_TTL));
    boolean backedOff = lastAttemptAt != null && lastAttemptAt.isAfter(now.minus(RETRY_BACKOFF));
    boolean shouldFetch = force || (!cacheFresh && !(lastSuccessAt == null && backedOff));
    if (shouldFetch) {
      fetchLatestRelease();
    }
    return buildDto(Instant.now());
  }

  private void fetchLatestRelease() {
    String slug = properties.update().repoSlug();
    String url = "https://api.github.com/repos/" + slug + "/releases/latest";
    HttpRequest request =
        HttpRequest.newBuilder()
            .uri(URI.create(url))
            .timeout(HTTP_TIMEOUT)
            .header("Accept", "application/vnd.github+json")
            .header("User-Agent", "passage-vpn-panel")
            .GET()
            .build();
    lastAttemptAt = Instant.now();
    try {
      HttpResponse<String> response =
          httpClient.send(request, HttpResponse.BodyHandlers.ofString());
      if (response.statusCode() != 200) {
        log.warn("Update check against {} returned HTTP {}", url, response.statusCode());
        return;
      }
      JsonNode body = objectMapper.readTree(response.body());
      String tag = body.path("tag_name").asText(null);
      if (tag == null || tag.isBlank()) {
        log.warn("Update check response from {} had no tag_name", url);
        return;
      }
      latestVersion = tag.trim();
      releaseUrl = body.path("html_url").asText(null);
      String published = body.path("published_at").asText(null);
      publishedAt = published != null ? Instant.parse(published) : null;
      lastSuccessAt = Instant.now();
    } catch (IOException e) {
      log.warn("Update check failed: {}", e.getMessage());
    } catch (InterruptedException e) {
      Thread.currentThread().interrupt();
      log.warn("Update check interrupted");
    }
  }

  private UpdateStatusDto buildDto(Instant now) {
    String current = resolveCurrentVersion();
    return new UpdateStatusDto(
        current,
        lastSuccessAt != null ? latestVersion : null,
        statusOf(current),
        lastSuccessAt != null ? releaseUrl : null,
        lastSuccessAt != null ? publishedAt : null,
        now);
  }

  private String statusOf(String current) {
    if (current == null || isDevVersion(current)) {
      return UpdateStatusDto.STATUS_UNKNOWN;
    }
    if (lastSuccessAt == null || latestVersion == null) {
      return UpdateStatusDto.STATUS_UNKNOWN;
    }
    return normalize(current).equalsIgnoreCase(normalize(latestVersion))
        ? UpdateStatusDto.STATUS_UP_TO_DATE
        : UpdateStatusDto.STATUS_UPDATE_AVAILABLE;
  }

  private String resolveCurrentVersion() {
    String configured = properties.update().currentVersion();
    if (configured != null && !configured.isBlank()) {
      return configured.trim();
    }
    String manifest = getClass().getPackage().getImplementationVersion();
    if (manifest != null && !manifest.isBlank()) {
      return manifest;
    }
    return FALLBACK_VERSION;
  }

  private boolean isDevVersion(String version) {
    String v = version.toLowerCase();
    return v.endsWith("-snapshot") || v.equals("dev") || v.equals("unknown");
  }

  private String normalize(String version) {
    String v = version.trim();
    return v.startsWith("v") || v.startsWith("V") ? v.substring(1) : v;
  }
}
