package com.passagevpn.audit;

import static org.assertj.core.api.Assertions.assertThat;

import com.passagevpn.TestPostgres;
import java.time.Instant;
import java.time.temporal.ChronoUnit;
import java.util.UUID;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.data.jpa.test.autoconfigure.DataJpaTest;
import org.springframework.boot.jdbc.test.autoconfigure.AutoConfigureTestDatabase;
import org.springframework.data.domain.Page;
import org.springframework.data.domain.PageRequest;

/**
 * Executes the audit search {@link org.springframework.data.jpa.domain.Specification} against a
 * real database to guard the dynamic-predicate query. Predicates must be built only for filters
 * actually present: nullable bind parameters break PostgreSQL ("could not determine data type of
 * parameter"), the regression that took down GET /api/admin/audit-logs on the postgres profile.
 */
@DataJpaTest
@AutoConfigureTestDatabase(replace = AutoConfigureTestDatabase.Replace.NONE)
class AuditLogRepositorySearchTest extends TestPostgres {

  private static final Instant BASE = Instant.now().truncatedTo(ChronoUnit.SECONDS);

  @Autowired private AuditLogRepository repository;

  @BeforeEach
  void seed() {
    repository.deleteAll();
    repository.save(entry("u1", "alice", "USER_CREATE", BASE.minus(3, ChronoUnit.DAYS)));
    repository.save(entry("u2", "Bob", "CERT_REVOKE", BASE.minus(2, ChronoUnit.DAYS)));
    repository.save(entry("u1", "alice", "AUTH_LOGIN", BASE.minus(1, ChronoUnit.DAYS)));
  }

  @Test
  void unfilteredSearchReturnsAllNewestFirst() {
    Page<AuditLog> page = search(null, null, null, null, null, PageRequest.of(0, 10));

    assertThat(page.getTotalElements()).isEqualTo(3);
    assertThat(page.getContent())
        .extracting(AuditLog::getAction)
        .containsExactly("AUTH_LOGIN", "CERT_REVOKE", "USER_CREATE");
  }

  @Test
  void actionFilterMatchesCaseInsensitiveSubstring() {
    Page<AuditLog> page = search("%cert%", null, null, null, null, PageRequest.of(0, 10));

    assertThat(page.getTotalElements()).isEqualTo(1);
    assertThat(page.getContent().get(0).getAction()).isEqualTo("CERT_REVOKE");
  }

  @Test
  void actorFilterMatchesExactIdOrNameSubstring() {
    Page<AuditLog> byId = search(null, "u2", null, null, null, PageRequest.of(0, 10));
    assertThat(byId.getContent()).extracting(AuditLog::getAction).containsExactly("CERT_REVOKE");

    Page<AuditLog> byName = search(null, "no-such-id", "%ali%", null, null, PageRequest.of(0, 10));
    assertThat(byName.getTotalElements()).isEqualTo(2);
    assertThat(byName.getContent()).extracting(AuditLog::getActorId).containsOnly("u1");
  }

  @Test
  void dateBoundsFilterInclusively() {
    Page<AuditLog> fromBound =
        search(null, null, null, BASE.minus(2, ChronoUnit.DAYS), null, PageRequest.of(0, 10));
    assertThat(fromBound.getTotalElements()).isEqualTo(2);

    Page<AuditLog> bothBounds =
        search(
            null,
            null,
            null,
            BASE.minus(2, ChronoUnit.DAYS),
            BASE.minus(2, ChronoUnit.DAYS),
            PageRequest.of(0, 10));
    assertThat(bothBounds.getContent())
        .extracting(AuditLog::getAction)
        .containsExactly("CERT_REVOKE");

    Page<AuditLog> emptyWindow =
        search(null, null, null, BASE.plus(1, ChronoUnit.DAYS), null, PageRequest.of(0, 10));
    assertThat(emptyWindow.getTotalElements()).isZero();
  }

  @Test
  void combinedFiltersNarrowResults() {
    Page<AuditLog> page =
        search(
            "%login%",
            "u1", "%alice%", BASE.minus(1, ChronoUnit.DAYS), null, PageRequest.of(0, 10));

    assertThat(page.getTotalElements()).isEqualTo(1);
    assertThat(page.getContent().get(0).getAction()).isEqualTo("AUTH_LOGIN");
  }

  @Test
  void paginationRespectsPageAndSize() {
    Page<AuditLog> firstPage = search(null, null, null, null, null, PageRequest.of(0, 2));
    Page<AuditLog> secondPage = search(null, null, null, null, null, PageRequest.of(1, 2));

    assertThat(firstPage.getTotalPages()).isEqualTo(2);
    assertThat(firstPage.getContent()).hasSize(2);
    assertThat(secondPage.getContent()).hasSize(1);
  }

  private Page<AuditLog> search(
      String actionPattern,
      String actorId,
      String actorNamePattern,
      Instant from,
      Instant to,
      PageRequest pageable) {
    return repository.findAll(
        AuditLogSpecifications.search(actionPattern, actorId, actorNamePattern, from, to),
        pageable);
  }

  private static AuditLog entry(
      String actorId, String actorName, String action, Instant createdAt) {
    return AuditLog.builder()
        .id(UUID.randomUUID().toString())
        .actorId(actorId)
        .actorName(actorName)
        .action(action)
        .category("TEST")
        .createdAt(createdAt)
        .build();
  }
}
