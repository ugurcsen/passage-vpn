# ---- Build stage: compile backend jar ----
# Context is the repository root (see docker-compose.yml).
FROM eclipse-temurin:25-jdk AS build
WORKDIR /workspace

COPY backend/gradle/ gradle/
COPY backend/gradlew backend/settings.gradle.kts backend/build.gradle.kts backend/gradle.properties ./
RUN --mount=type=cache,target=/root/.gradle/caches \
    ./gradlew --no-daemon dependencies > /dev/null 2>&1 || true

COPY backend/src src
RUN --mount=type=cache,target=/root/.gradle/caches \
    ./gradlew --no-daemon bootJar

# ---- Runtime stage: JRE + easy-rsa + openvpn (PKI authority) ----
FROM eclipse-temurin:25-jre
# Release tag baked into the image so the panel can report its own version
# (consumed via passage.update.current-version; local builds fall back to "dev").
ARG APP_VERSION=dev
ENV PASSAGE_UPDATE_CURRENT_VERSION=${APP_VERSION}
RUN apt-get update && apt-get install -y --no-install-recommends \
        easy-rsa \
        openvpn \
        openssl \
        python3 \
        bash \
        curl \
        ca-certificates \
    && ln -s /usr/share/easy-rsa/easyrsa /usr/local/bin/easyrsa \
    && rm -rf /var/lib/apt/lists/*

ENV PASSAGE_DATA_DIR=/var/lib/passage \
    PASSAGE_PKI_DIR=/etc/passage/pki \
    PASSAGE_CCD_DIR=/etc/passage/ccd \
    PASSAGE_CONFIG_DIR=/etc/passage/config \
    PASSAGE_SCRIPTS_SRC_DIR=/app/openvpn-scripts \
    # Bounded JVM heap (60% of the container limit) + tight metaspace so the JVM
    # never balloons past the container memory cgroup; exit on OOM instead of hanging.
    JAVA_TOOL_OPTIONS="-XX:MaxRAMPercentage=60 -XX:MaxMetaspaceSize=256m -XX:+ExitOnOutOfMemoryError"
RUN mkdir -p "$PASSAGE_DATA_DIR" "$PASSAGE_PKI_DIR" "$PASSAGE_CCD_DIR" "$PASSAGE_CONFIG_DIR"

WORKDIR /app
COPY --from=build /workspace/build/libs/*.jar app.jar
# Template helper scripts (rendered with the internal token at startup).
COPY openvpn/scripts/ /app/openvpn-scripts/

EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app/app.jar"]
