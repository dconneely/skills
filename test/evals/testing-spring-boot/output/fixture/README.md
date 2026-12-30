# parcels

A small service that registers parcels and books a carrier to collect them. It keeps parcels and
their movements in an H2 database.

Run the tests with `./gradlew test`. The build works offline: the libraries that Spring Boot manages
are already downloaded, its test starters included, and nothing else can be added.
