package com.passagevpn.audit;

import java.time.Instant;
import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.data.jpa.repository.JpaSpecificationExecutor;
import org.springframework.data.jpa.repository.Modifying;
import org.springframework.data.jpa.repository.Query;

/**
 * Persistence for {@link AuditLog} rows. Filtered search is served by {@link
 * JpaSpecificationExecutor} with {@link AuditLogSpecifications}: predicates are built only for
 * filters actually present, so no nullable bind parameters reach the JDBC driver (PostgreSQL cannot
 * infer types for untyped nulls, which broke the former {@code :param is null or ...} JPQL).
 */
public interface AuditLogRepository
    extends JpaRepository<AuditLog, String>, JpaSpecificationExecutor<AuditLog> {

  @Modifying
  @Query("delete from AuditLog a where a.createdAt < :cutoff")
  int deleteOlderThan(Instant cutoff);
}
