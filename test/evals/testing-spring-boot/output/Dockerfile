# Tests a copy of the fixture with no network: everything it could need is downloaded here.
FROM gradle:9-jdk25
ENV GRADLE_USER_HOME=/gradle-user
WORKDIR /warm
COPY fixture/ .
# Every test starter the fixture could need, so that a run can add one offline
RUN printf '%s\n' \
  'dependencies {' \
  '  for (name in listOf("webmvc", "validation", "security", "data-jpa", "restclient", "jackson", "jdbc"))' \
  '    testImplementation("org.springframework.boot:spring-boot-starter-$name-test")' \
  '  testImplementation("org.springframework.security:spring-security-test")' \
  '}' >> build.gradle.kts \
  && mkdir -p src/test/java \
  && printf 'class WarmTest { @org.junit.jupiter.api.Test void warm() {} }\n' > src/test/java/WarmTest.java \
  && gradle --no-daemon test
COPY verbose.gradle.kts /gradle-user/init.d/
COPY score.sh /score.sh
WORKDIR /
