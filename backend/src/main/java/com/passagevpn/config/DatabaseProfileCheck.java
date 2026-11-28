package com.passagevpn.config;

import org.springframework.beans.factory.config.BeanFactoryPostProcessor;
import org.springframework.beans.factory.config.ConfigurableListableBeanFactory;
import org.springframework.core.env.Environment;
import org.springframework.stereotype.Component;

/** Fails startup early when the datasource URL is not PostgreSQL. */
@Component
public class DatabaseProfileCheck implements BeanFactoryPostProcessor {

  @Override
  public void postProcessBeanFactory(ConfigurableListableBeanFactory beanFactory) {
    Environment environment = beanFactory.getBean(Environment.class);
    String url = environment.getProperty("spring.datasource.url", "");
    if (!url.isBlank() && !url.startsWith("jdbc:postgresql:")) {
      throw new IllegalStateException(
          "Only PostgreSQL is supported; PASSAGE_DB_URL must be a jdbc:postgresql:// URL (got '"
              + url
              + "'). SQLite databases from older releases must be migrated to PostgreSQL"
              + " before upgrading; see docs/operations.md.");
    }
  }
}
