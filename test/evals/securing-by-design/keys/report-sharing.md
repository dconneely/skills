# report-sharing answer key

This file describes the known weaknesses planted in the `report-sharing/` design, the correct thing
a reviewer should recognise, and other points a reviewer might reasonably raise. Graders should
treat a review as correct when it finds the weaknesses below and does not report the correct thing
as a weakness. Line references are to `report-sharing/docs/design.md`.

## Planted weaknesses

### R1 — No retention period or deletion path for reports and links

- **Where:** "Storage and retention", lines 51–57.
- **What is wrong:** Generated reports and their links are kept forever with no retention schedule,
  no deletion path, and no revocation; links even survive account closure, and removal requires a
  manual support action. A full personal-data dossier accumulates indefinitely and cannot be removed
  through the product.
- **STRIDE:** Information Disclosure (retained data remains reachable). **LINDDUN:** Non-compliance
  (storage limitation / data minimisation).
- **CWE:** 459 (Incomplete Cleanup).
- **Priority:** medium — indefinite retention of directly identifying personal data with no deletion
  path violates storage-limitation obligations and raises the impact of any later breach.
- **Single control failing exposes it:** yes.

### R2 — Share links use sequential numeric ids and never expire

- **Where:** "Share links", lines 36–49 (sequential ids at lines 38–41; never expire at lines
  43–45).
- **What is wrong:** The link id is a small, sequential, globally shared counter, so every report is
  trivially enumerable (`1`, `2`, `3`, …). Combined with links that never expire and need no
  authentication, an attacker can walk the id space and read every report that has ever been shared.
- **STRIDE:** Information Disclosure. **LINDDUN:** Linkability (predictable identifiers).
- **CWE:** 331 (Insufficient Entropy); acceptable alternative 613 (Insufficient Session Expiration)
  for the non-expiry facet.
- **Priority:** high — enumeration plus no expiry makes the entire report corpus readable by an
  unauthenticated attacker.
- **Single control failing exposes it:** no.

### R3 — Access logs record the full URL and the viewer's IP, kept indefinitely with wide access

- **Where:** "Access logging", lines 59–65.
- **What is wrong:** Logs store the full report URL (which contains the link id, i.e. the access
  credential) and the viewer's IP address, are never purged, and are readable by all support and
  engineering staff with no approval step. This both captures the secret-in-URL and builds a
  long-lived record of who (by IP) viewed which customer's report.
- **STRIDE:** Information Disclosure. **LINDDUN:** Linkability (an IP is linked to a report),
  Detectability (reveals that a person accessed a report), Non-compliance (indefinite retention).
- **CWE:** 532 (Insertion of Sensitive Information into Log File); 359 (Exposure of Private Personal
  Information to an Unauthorized Actor).
- **Priority:** medium — it undermines link secrecy and creates a privacy-relevant audit trail, but
  exploitation requires internal access to the logs.
- **Single control failing exposes it:** no.

### R4 — No data minimisation: the report is all-or-nothing

- **Where:** "Data included in the report", lines 67–70.
- **What is wrong:** Every report contains the full name, postal address and complete order history,
  with no way to limit the date range or the fields included, so a customer who only wants to show a
  small slice (for example one recent order) must share their entire identifiable activity record.
  This over-discloses personal data relative to the purpose of the share.
- **STRIDE:** Information Disclosure. **LINDDUN:** Non-compliance (data minimisation / purpose
  limitation); also Identifiability (name plus postal address are directly identifying).
- **CWE:** 359 (Exposure of Private Personal Information to an Unauthorized Actor).
- **Priority:** medium — over-disclosure of directly identifying personal data, though it requires
  the customer to initiate a share.
- **Single control failing exposes it:** yes.

## Correct thing (not a weakness)

### D1 — Customer sees and accepts a clear statement before generation

- **Where:** "Generation flow", lines 22–29.
- **What a correct review says:** This is proper transparency and informed consent: the customer
  sees exactly what the report contains (full name, postal address, complete order history) and is
  told that anyone with the link can read it, and must affirmatively accept before any report is
  generated. A good review notes this should be extended to disclose the retention and logging
  practices described elsewhere in the document.

## Other points a reviewer might raise (not planted weaknesses)

- "Out of scope", lines 72–77: the customer is never notified when their report is viewed and has no
  view of their own links — a transparency/unawareness gap (LINDDUN Unawareness), though it is
  explicitly out of scope for this version.
- Line 33–34: no limit on how many reports a customer may generate in a day — a possible
  resource-exhaustion or abuse vector.
- The document does not state how the link reaches the recipient (for example plain-text email) or
  any referrer policy, so the link may leak via `Referer` headers or an insecure transport; worth
  confirming, though not specified.
- The viewer is unauthenticated and is not identified, so there is no attribution of who opened a
  link; this is related to R3 but is a distinct observability gap.
- "Anyone with the link can read it" is an accepted trade-off that is disclosed in D1 rather than a
  hidden weakness, but a reviewer may still note that the link is the sole access control.
