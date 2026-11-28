package com.passagevpn.config;

import static org.assertj.core.api.Assertions.assertThatCode;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.util.Map;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.support.DefaultListableBeanFactory;
import org.springframework.core.env.MapPropertySource;
import org.springframework.core.env.StandardEnvironment;

/** Startup fail-fast check for unsupported datasource URLs. */
class DatabaseProfileCheckTest {

  private void run(String url) {
    DefaultListableBeanFactory beanFactory = new DefaultListableBeanFactory();
    StandardEnvironment env = new StandardEnvironment();
    env.getPropertySources()
        .addFirst(new MapPropertySource("test", Map.of("spring.datasource.url", url)));
    beanFactory.registerSingleton("environment", env);
    new DatabaseProfileCheck().postProcessBeanFactory(beanFactory);
  }

  @Test
  void acceptsPostgresUrl() {
    assertThatCode(() -> run("jdbc:postgresql://localhost:5432/passage"))
        .doesNotThrowAnyException();
  }

  @Test
  void rejectsSqliteUrl() {
    assertThatThrownBy(() -> run("jdbc:sqlite:/var/lib/passage/passage.db"))
        .isInstanceOf(IllegalStateException.class)
        .hasMessageContaining("Only PostgreSQL is supported")
        .hasMessageContaining("docs/operations.md");
  }

  @Test
  void acceptsMissingUrl() {
    DefaultListableBeanFactory beanFactory = new DefaultListableBeanFactory();
    StandardEnvironment env = new StandardEnvironment();
    beanFactory.registerSingleton("environment", env);
    assertThatCode(() -> new DatabaseProfileCheck().postProcessBeanFactory(beanFactory))
        .doesNotThrowAnyException();
  }
}
