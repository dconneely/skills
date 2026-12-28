---
ownership: authored
---

# OWASP Categories and CWE

Read this when labelling threats with an OWASP category or a CWE, the `Category` column of the
threats table. Use the IDs exactly as listed, with the year; never mix editions.

## Contents

- OWASP Top 10:2025
- OWASP API Security Top 10:2023
- OWASP Top 10 for LLM Applications 2025
- OWASP Top 10 for Agentic Applications 2026
- CWE
- From STRIDE to a category

## OWASP Top 10:2025

| ID       | Name                                   |
| -------- | -------------------------------------- |
| A01:2025 | Broken Access Control                  |
| A02:2025 | Security Misconfiguration              |
| A03:2025 | Software Supply Chain Failures         |
| A04:2025 | Cryptographic Failures                 |
| A05:2025 | Injection                              |
| A06:2025 | Insecure Design                        |
| A07:2025 | Authentication Failures                |
| A08:2025 | Software or Data Integrity Failures    |
| A09:2025 | Security Logging and Alerting Failures |
| A10:2025 | Mishandling of Exceptional Conditions  |

SSRF is part of A01:2025 in this edition. The 2021 edition numbered and named categories
differently, so translate from the name, never from the number.

## OWASP API Security Top 10:2023

Use these for HTTP, GraphQL and RPC APIs, alongside the Top 10.

| ID         | Name                                            |
| ---------- | ----------------------------------------------- |
| API1:2023  | Broken Object Level Authorization               |
| API2:2023  | Broken Authentication                           |
| API3:2023  | Broken Object Property Level Authorization      |
| API4:2023  | Unrestricted Resource Consumption               |
| API5:2023  | Broken Function Level Authorization             |
| API6:2023  | Unrestricted Access to Sensitive Business Flows |
| API7:2023  | Server Side Request Forgery                     |
| API8:2023  | Security Misconfiguration                       |
| API9:2023  | Improper Inventory Management                   |
| API10:2023 | Unsafe Consumption of APIs                      |

## OWASP Top 10 for LLM Applications 2025

Use these for any component that calls a model, retrieves context for one, or acts on its output.

| ID         | Name                             |
| ---------- | -------------------------------- |
| LLM01:2025 | Prompt Injection                 |
| LLM02:2025 | Sensitive Information Disclosure |
| LLM03:2025 | Supply Chain                     |
| LLM04:2025 | Data and Model Poisoning         |
| LLM05:2025 | Improper Output Handling         |
| LLM06:2025 | Excessive Agency                 |
| LLM07:2025 | System Prompt Leakage            |
| LLM08:2025 | Vector and Embedding Weaknesses  |
| LLM09:2025 | Misinformation                   |
| LLM10:2025 | Unbounded Consumption            |

## OWASP Top 10 for Agentic Applications 2026

Use these, as well as the LLM list, when a model plans and calls tools, keeps memory, or talks to
other agents. Published December 2025; the names are as in OWASP's PDF of the list.

| ID    | Name                                 |
| ----- | ------------------------------------ |
| ASI01 | Agent Goal Hijack                    |
| ASI02 | Tool Misuse and Exploitation         |
| ASI03 | Identity and Privilege Abuse         |
| ASI04 | Agentic Supply Chain Vulnerabilities |
| ASI05 | Unexpected Code Execution (RCE)      |
| ASI06 | Memory & Context Poisoning           |
| ASI07 | Insecure Inter-Agent Communication   |
| ASI08 | Cascading Failures                   |
| ASI09 | Human-Agent Trust Exploitation       |
| ASI10 | Rogue Agents                         |

## CWE

Give a CWE where the threat is a recognisable weakness, so that the threat model, scanners and code
review use the same vocabulary. Use the most specific CWE that fits, such as CWE-639 (authorisation
bypass through a user-controlled key) rather than CWE-284 (improper access control). Leave it empty
for threats that are about the business or the design as a whole, rather than force a poor match.
The [CWE Top 25][cwe-top25] is a guide to the weaknesses that are most often exploited; it is not a
checklist.

MITRE marks each entry's [mapping usage][cwe-mapping]. Categories, views and deprecated entries are
prohibited for mapping, and abstract weaknesses such as CWE-284, CWE-200 and CWE-400 are
discouraged: use a child weakness instead. The validator reads the usage from
`assets/cwe-4.20-mapping-usage.txt` and reports both.

## From STRIDE to a Category

A first guide, not a rule; choose from the abuse path, not the STRIDE letter.

| STRIDE                 | Usual Top 10:2025 categories | Common CWEs                        |
| ---------------------- | ---------------------------- | ---------------------------------- |
| Spoofing               | A07                          | CWE-290, CWE-306, CWE-347, CWE-384 |
| Tampering              | A05, A08                     | CWE-89, CWE-78, CWE-502, CWE-494   |
| Repudiation            | A09                          | CWE-778, CWE-117                   |
| Information disclosure | A01, A02, A04                | CWE-359, CWE-209, CWE-319, CWE-22  |
| Denial of service      | A06, A10                     | CWE-770, CWE-1333                  |
| Elevation of privilege | A01                          | CWE-639, CWE-862, CWE-863, CWE-250 |

All of these are allowed, or allowed with review, for mapping in CWE 4.20.

## Sources

- OWASP, [Top 10:2025][top10]
- OWASP, [API Security Top 10:2023][api]
- OWASP GenAI Security Project, [Top 10 for LLM Applications 2025][llm]
- OWASP GenAI Security Project, [Top 10 for Agentic Applications 2026][agentic] ([PDF][agentic-pdf])
- MITRE, [CWE Top 25][cwe-top25] and [CWE mapping guidance][cwe-mapping]

[top10]: https://top10.owasp.org/2025
[api]: https://api-security.owasp.org/editions/2023/en/0x11-t10
[llm]: https://genai.owasp.org/llm-top-10/
[agentic]: https://genai.owasp.org/resource/owasp-top-10-for-agentic-applications-for-2026/
[agentic-pdf]: https://genai.owasp.org/download/52117/
[cwe-top25]: https://cwe.mitre.org/top25/
[cwe-mapping]: https://cwe.mitre.org/documents/cwe_usage/guidance.html
