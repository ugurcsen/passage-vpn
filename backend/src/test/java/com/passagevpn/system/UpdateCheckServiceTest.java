package com.passagevpn.system;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.mock;
import static org.mockito.Mockito.times;
import static org.mockito.Mockito.verify;
import static org.mockito.Mockito.when;

import com.fasterxml.jackson.databind.ObjectMapper;
import com.passagevpn.api.admin.UpdateStatusDto;
import com.passagevpn.config.PassageProperties;
import java.io.IOException;
import java.net.http.HttpClient;
import java.net.http.HttpRequest;
import java.net.http.HttpResponse;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;

/** Unit tests for {@link UpdateCheckService}. */
class UpdateCheckServiceTest {

  private static final String RELEASE_JSON =
      """
      {
        "tag_name": "v0.1.0-beta.29",
        "html_url": "https://github.com/ugurcsen/passage-vpn/releases/tag/v0.1.0-beta.29",
        "published_at": "2026-08-20T10:00:00Z"
      }
      """;

  private final ObjectMapper objectMapper = new ObjectMapper();
  private HttpClient httpClient;

  @BeforeEach
  void setUp() {
    httpClient = mock(HttpClient.class);
  }

  private UpdateCheckService serviceWith(String repository, String currentVersion) {
    return new UpdateCheckService(
        new PassageProperties(
            "./data",
            "OpenVPN Panel",
            "secret-token",
            null,
            null,
            null,
            null,
            new PassageProperties.Update(repository, currentVersion)),
        objectMapper,
        httpClient);
  }

  @SuppressWarnings("unchecked")
  private void respondWith(int statusCode, String body) throws Exception {
    HttpResponse<String> response = mock(HttpResponse.class);
    when(response.statusCode()).thenReturn(statusCode);
    when(response.body()).thenReturn(body);
    when(httpClient.send(any(HttpRequest.class), any(HttpResponse.BodyHandler.class)))
        .thenReturn((HttpResponse) response);
  }

  @Test
  void equalVersionsReportUpToDateIgnoringVPrefix() throws Exception {
    respondWith(200, RELEASE_JSON);
    UpdateStatusDto dto = serviceWith("ugurcsen/passage-vpn", "v0.1.0-beta.29").check(true);
    assertThat(dto.status()).isEqualTo(UpdateStatusDto.STATUS_UP_TO_DATE);
    assertThat(dto.currentVersion()).isEqualTo("v0.1.0-beta.29");
    assertThat(dto.latestVersion()).isEqualTo("v0.1.0-beta.29");
    assertThat(dto.releaseUrl()).contains("/releases/tag/v0.1.0-beta.29");
    assertThat(dto.publishedAt()).isNotNull();
  }

  @Test
  void olderCurrentReportsUpdateAvailable() throws Exception {
    respondWith(200, RELEASE_JSON);
    UpdateStatusDto dto = serviceWith("ugurcsen/passage-vpn", "v0.1.0-beta.28").check(false);
    assertThat(dto.status()).isEqualTo(UpdateStatusDto.STATUS_UPDATE_AVAILABLE);
  }

  @Test
  void snapshotBuildsStayUnknownEvenWhenReleaseFound() throws Exception {
    respondWith(200, RELEASE_JSON);
    UpdateStatusDto dto = serviceWith("ugurcsen/passage-vpn", "0.1.0-SNAPSHOT").check(false);
    assertThat(dto.status()).isEqualTo(UpdateStatusDto.STATUS_UNKNOWN);
    // Latest release info is still surfaced for transparency.
    assertThat(dto.latestVersion()).isEqualTo("v0.1.0-beta.29");
  }

  @Test
  void githubFailureNeverThrowsAndStaysUnknown() throws Exception {
    when(httpClient.send(any(HttpRequest.class), any(HttpResponse.BodyHandler.class)))
        .thenThrow(new IOException("connection refused"));
    UpdateStatusDto dto = serviceWith("ugurcsen/passage-vpn", "v0.1.0-beta.29").check(false);
    assertThat(dto.status()).isEqualTo(UpdateStatusDto.STATUS_UNKNOWN);
    assertThat(dto.latestVersion()).isNull();
    assertThat(dto.checkedAt()).isNotNull();
  }

  @Test
  void nonOkHttpStatusIsHandledAsFailure() throws Exception {
    respondWith(403, "{\"message\":\"rate limited\"}");
    UpdateStatusDto dto = serviceWith("ugurcsen/passage-vpn", "v0.1.0-beta.28").check(false);
    assertThat(dto.status()).isEqualTo(UpdateStatusDto.STATUS_UNKNOWN);
  }

  @Test
  void successfulResultIsCachedUntilForced() throws Exception {
    respondWith(200, RELEASE_JSON);
    UpdateCheckService service = serviceWith("ugurcsen/passage-vpn", "v0.1.0-beta.28");
    service.check(false);
    UpdateStatusDto cached = service.check(false);
    verify(httpClient, times(1)).send(any(HttpRequest.class), any(HttpResponse.BodyHandler.class));
    assertThat(cached.status()).isEqualTo(UpdateStatusDto.STATUS_UPDATE_AVAILABLE);
    service.check(true);
    verify(httpClient, times(2)).send(any(HttpRequest.class), any(HttpResponse.BodyHandler.class));
  }
}
