package com.passagevpn.api.admin;

import java.time.Instant;

/**
 * Result of comparing the running panel version against the latest published GitHub release.
 *
 * @param currentVersion version resolved from the deployment (env override or jar manifest); null
 *     when unknown (e.g. dev builds)
 * @param latestVersion latest release tag from GitHub; null when the check has not succeeded
 * @param status one of {@code UPDATE_AVAILABLE}, {@code UP_TO_DATE}, {@code UNKNOWN}
 * @param releaseUrl HTML page of the latest release; null when unavailable
 * @param publishedAt when the latest release was published; null when unavailable
 * @param checkedAt when the backend last attempted a check
 */
public record UpdateStatusDto(
    String currentVersion,
    String latestVersion,
    String status,
    String releaseUrl,
    Instant publishedAt,
    Instant checkedAt) {

  public static final String STATUS_UPDATE_AVAILABLE = "UPDATE_AVAILABLE";
  public static final String STATUS_UP_TO_DATE = "UP_TO_DATE";
  public static final String STATUS_UNKNOWN = "UNKNOWN";
}
