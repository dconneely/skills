// Show why a test failed on the console, since a run cannot open the report
allprojects {
  tasks.withType<Test>().configureEach {
    testLogging {
      events("passed", "failed")
      exceptionFormat = org.gradle.api.tasks.testing.logging.TestExceptionFormat.FULL
    }
  }
}
