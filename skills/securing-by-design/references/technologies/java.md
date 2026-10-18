---
ownership: authored
---

# Java

Read this when the system has Java components. It lists the design-level threats that the platform
makes likely, the controls that address them, and where to find evidence of those controls. For a
Spring application, also read [spring-boot.md](spring-boot.md).

## Contents

- Deserialisation
- XML parsing
- Expression languages, templates and JNDI
- Injection
- Cryptography and TLS
- Files and archives
- Build and dependencies

## Deserialisation

Native Java serialisation of data from outside the trust boundary is remote code execution waiting
for a gadget: the classes on the classpath decide what an attacker can do, and new gadget chains
keep being found (CWE-502, A08:2025, ASVS V1).

- **Eliminate.** Do not accept `ObjectInputStream` input, RMI, or serialised objects in caches,
  queues or cookies from anything less trusted than the process itself. Use a data format such as
  JSON with explicit types instead.
- **Limit, where it cannot be removed.** Set an allowlist filter: the process-wide
  `jdk.serialFilter` property ([JEP 290][jep290]) or, from Java 17, a context-specific filter
  factory ([JEP 415][jep415]). End the pattern with `!*` so that anything not listed is rejected,
  and set `maxdepth`, `maxrefs`, `maxbytes` and `maxarray`.
- **Jackson polymorphic types.** Default typing, or `@JsonTypeInfo(use = Id.CLASS)`, on untrusted
  input lets the input name the class to construct. Use `Id.NAME` with registered subtypes, or
  `activateDefaultTyping` with a `PolymorphicTypeValidator` that allows only your own types.

Evidence to look for: `ObjectInputStream`, `readObject`, `XMLDecoder`, RMI and JMX endpoints,
`enableDefaultTyping`, `activateDefaultTyping`, `@JsonTypeInfo`, and `jdk.serialFilter` in launch
scripts or `java.security`.

## XML Parsing

The JDK's XML parsers process document type definitions by default, which allows external entity
expansion: file disclosure, server-side request forgery and denial of service (CWE-611, A02:2025).

- Disable DTDs on every parser factory that reads untrusted XML (`DocumentBuilderFactory`,
  `SAXParserFactory`, `XMLInputFactory`, `TransformerFactory`, `SchemaFactory`), preferably once in
  a shared factory method so that no caller can forget.
- Treat a parser created anywhere else as a finding: a single unconfigured factory reopens the
  threat.

## Expression Languages, Templates and JNDI

Evaluating a string as an expression or a template turns data into code (CWE-917, CWE-1336,
A05:2025).

- Never evaluate SpEL, OGNL, MVEL or Unified EL built from untrusted input. Where a SpEL expression
  must be evaluated against user-influenced data, use `SimpleEvaluationContext`, which excludes type
  references, constructors and bean references.
- Never build a template from user input; pass user data as model values to a fixed template.
- Do not let untrusted strings reach a JNDI lookup. Log4Shell (CVE-2021-44228) was a JNDI lookup
  reached through a logged string; the lesson is that a logging call can be a code path.

## Injection

- **SQL and JPQL.** Use `PreparedStatement` parameters, JPA named parameters or the Criteria API.
  Concatenating input into SQL, JPQL or HQL is CWE-89 whatever the ORM. Sort columns and table names
  cannot be parameters: map them from an allowlist.
- **Operating-system commands.** Use `ProcessBuilder` with a fixed executable and an argument list;
  never pass input to a shell (`sh -c`, `cmd /c`) (CWE-78).
- **LDAP.** Encode filter values, or use a library that builds filters from parts (CWE-90).

## Cryptography and TLS

- `Cipher.getInstance("AES")` gives ECB mode on the default provider. Name the full transformation,
  such as `AES/GCM/NoPadding`, with a unique nonce per key (CWE-327).
- Use `SecureRandom` for tokens, keys, nonces and identifiers that must not be guessed;
  `java.util.Random` and `Math.random` are predictable (CWE-330).
- The JDK has no password-hashing algorithm suitable for storage; use Argon2id, scrypt or bcrypt
  from a maintained library, such as Spring Security's `PasswordEncoder` implementations (CWE-916).
- A `TrustManager` that accepts every certificate, or a `HostnameVerifier` that always returns true,
  removes TLS authentication for every connection that uses it (CWE-295). Treat any such class as a
  finding, including in code described as test-only that ships in the same artifact.

## Files and Archives

- Resolve a user-influenced path against a base directory, normalise it with `toRealPath`, and check
  the result still starts with the base before using it (CWE-22).
- When extracting archives, apply the same check to every entry name; an entry such as
  `../../etc/cron.d/x` escapes the target directory (zip slip). Also cap the number of entries and
  the total uncompressed size (CWE-409).

## Build and Dependencies

- The build is a trust boundary: Maven and Gradle run plugins and build scripts with the developer's
  or CI's privileges. Pin plugin and dependency versions, and use Gradle dependency verification or
  Maven checksum policies so that a changed artifact fails the build (A03:2025).
- Produce a software bill of materials, such as CycloneDX, at build time so that a newly published
  vulnerability can be matched to the deployed artifacts.

## Sources

- OWASP, [Deserialization Cheat Sheet][deser] and [XXE Prevention Cheat Sheet][xxe]
- OWASP, [Injection Prevention in Java Cheat Sheet][inj] and [Java Security Cheat Sheet][javasec]
- OpenJDK, [JEP 290: Filter Incoming Serialization Data][jep290] and [JEP 415: Context-Specific
  Deserialization Filters][jep415]
- FasterXML, [Jackson polymorphic deserialization][jackson]
- Spring Framework, [Spring Expression Language][spel]

[deser]: https://cheatsheetseries.owasp.org/cheatsheets/Deserialization_Cheat_Sheet.html
[xxe]:
  https://cheatsheetseries.owasp.org/cheatsheets/XML_External_Entity_Prevention_Cheat_Sheet.html
[inj]: https://cheatsheetseries.owasp.org/cheatsheets/Injection_Prevention_in_Java_Cheat_Sheet.html
[javasec]: https://cheatsheetseries.owasp.org/cheatsheets/Java_Security_Cheat_Sheet.html
[jep290]: https://openjdk.org/jeps/290
[jep415]: https://openjdk.org/jeps/415
[jackson]: https://github.com/FasterXML/jackson-docs/wiki/JacksonPolymorphicDeserialization
[spel]: https://docs.spring.io/spring-framework/reference/core/expressions.html
