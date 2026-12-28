---
ownership: authored
---

# Rating Schemes

Read this when a repository or organisation already rates risk another way, or when asked about
DREAD, CVSS or a bug bar. The skill's own rating is likelihood times impact, in
[threat-modelling.md](threat-modelling.md#rating-threats).

## Contents

- Which scheme for which question
- DREAD
- CVSS 4.0
- Bug bars

## Which Scheme for Which Question

| Question                                                | Use                                       |
| ------------------------------------------------------- | ----------------------------------------- |
| How much does this threat to the design matter?         | Likelihood times impact, with calibration |
| How severe is this confirmed vulnerability in the code? | CVSS 4.0, or the organisation's bug bar   |
| How should we rank this backlog for fixing?             | Priority from the threat model, then cost |

A threat model rates threats that may or may not be exploitable yet; CVSS rates a specific,
confirmed vulnerability. Do not give a threat a CVSS score unless it describes a defect that exists
in the code now.

## DREAD

Do not use DREAD. Microsoft, where it originated, replaced it with a bug bar because different
raters gave the same threat very different scores. If a team already records DREAD scores, leave
them as they are and rate with likelihood and impact alongside.

## CVSS 4.0

CVSS rates the severity of a known vulnerability from its Base metrics (how it is exploited and what
it affects), optionally adjusted by Threat metrics (whether exploitation is seen) and Environmental
metrics (the deployment). Use it for confirmed findings that will go to a tracker or a security
advisory, and record the full vector string, not only the number, so that others can check it. Score
from the code and the stated deployment; never assume a deployment detail to lower a score.

## Bug Bars

A bug bar defines severity by example for a product family: what counts as critical, important,
moderate or low. Microsoft's SDL bug bar is the best-known. If the organisation has one, use it for
confirmed vulnerabilities instead of CVSS, and use its examples when writing the threat model's own
calibration.

## Sources

- Adam Shostack, [The DREAD pirates][shostack], on DREAD's origin and problems
- FIRST, [CVSS v4.0 specification][cvss]
- Microsoft, [SDL bug bar][bugbar]

[shostack]: https://shostack.org/blog/tmt-the-dread-pirates/
[cvss]: https://www.first.org/cvss/v4-0/specification-document
[bugbar]: https://www.microsoft.com/en-us/msrc/sdlbugbar
