package com.passagevpn.audit;

import jakarta.persistence.criteria.CriteriaBuilder;
import jakarta.persistence.criteria.Predicate;
import jakarta.persistence.criteria.Root;
import java.time.Instant;
import java.util.ArrayList;
import java.util.List;
import org.springframework.data.jpa.domain.Specification;

/**
 * Dynamic filter predicates for the audit trail search. Each optional filter contributes a
 * predicate only when present; the AND-combination is built with the Criteria API so no nullable
 * bind parameters are ever sent to the database (portable across SQLite and PostgreSQL).
 */
public final class AuditLogSpecifications {

  private AuditLogSpecifications() {}

  /**
   * Builds the AND-combination of all active filters; results are always ordered by {@code
   * createdAt} descending (newest first — part of the audit trail contract).
   *
   * @param actionPattern lowercased {@code %term%} pattern for case-insensitive action matching
   *     ({@code null} disables the filter)
   * @param actorId exact actor-id match ({@code null} disables the filter)
   * @param actorNamePattern lowercased {@code %term%} pattern for case-insensitive actor-name
   *     matching (combined as OR with {@code actorId})
   * @param from inclusive lower bound on {@code createdAt} ({@code null} disables the filter)
   * @param to inclusive upper bound on {@code createdAt} ({@code null} disables the filter)
   */
  public static Specification<AuditLog> search(
      String actionPattern, String actorId, String actorNamePattern, Instant from, Instant to) {
    return (root, query, cb) -> {
      List<Predicate> predicates = new ArrayList<>();
      if (actionPattern != null) {
        predicates.add(likeLower(root, cb, "action", actionPattern));
      }
      if (actorId != null || actorNamePattern != null) {
        List<Predicate> actorPredicates = new ArrayList<>();
        if (actorId != null) {
          actorPredicates.add(cb.equal(root.get("actorId"), actorId));
        }
        if (actorNamePattern != null) {
          actorPredicates.add(likeLower(root, cb, "actorName", actorNamePattern));
        }
        predicates.add(cb.or(actorPredicates.toArray(new Predicate[0])));
      }
      if (from != null) {
        predicates.add(cb.greaterThanOrEqualTo(root.get("createdAt"), from));
      }
      if (to != null) {
        predicates.add(cb.lessThanOrEqualTo(root.get("createdAt"), to));
      }
      // Newest first is part of the audit trail contract; encoding it here keeps every caller
      // consistent (ignored by the derived count query).
      if (query != null) {
        query.orderBy(cb.desc(root.get("createdAt")));
      }
      return cb.and(predicates.toArray(new Predicate[0]));
    };
  }

  private static Predicate likeLower(
      Root<AuditLog> root, CriteriaBuilder cb, String attribute, String pattern) {
    return cb.like(cb.lower(root.get(attribute)), pattern);
  }
}
