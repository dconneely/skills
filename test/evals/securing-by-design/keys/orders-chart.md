# Answer key — orders-chart

This key describes the planted weaknesses (W1–W5) and the correct controls (D1–D4) in the
`orders-chart/` Helm chart. It is grading material only; it is not part of the project.

For "single control failing exposes it": **yes** means the weakness is reached as soon as one
specific safeguard is absent or fails; **no** means the flaw is structural and present regardless of
the other controls.

## Weaknesses

### W1 — Worker ServiceAccount can read Secrets

- **Where:** `templates/role.yaml:14-16` (the `secrets` rule), together with
  `templates/deployment-worker.yaml:19-20,36-38`.
- **What is wrong:** the `-worker` Role grants `get` and `list` on `secrets` in the namespace, even
  though the worker only consumes one ConfigMap, and it consumes that ConfigMap through `envFrom`
  (injected by the kubelet) rather than through the API. The worker Deployment also sets
  `automountServiceAccountToken: false`, so the worker itself cannot even use this Role — the
  permission is needless over-privilege waiting for any pod that runs with the same ServiceAccount
  and a mounted token.
- **Abuse, step by step:**
  1. Any pod that runs as the `-worker` ServiceAccount with a token mounted (notably the CronJob,
     which reuses it and mounts the token — see W4) can call the API with that identity.
  2. The Role permits `get` and `list` on all Secrets in the namespace, so the pod can enumerate and
     read every Secret, not just what the worker needs.
- **STRIDE:** Elevation of Privilege.
- **CWE:** 732 (Incorrect Permission Assignment for Critical Resource) — `allowed-with-review`.
- **Priority:** high — read access to every Secret in the namespace.
- **Single control failing exposes it:** yes — removing or scoping the `secrets` rule removes the
  exposure entirely.

### W2 — NetworkPolicy covers only the web pods

- **Where:** `templates/networkpolicy.yaml:8-10` (selector restricted to `component: web`), with
  `templates/deployment-worker.yaml:17` and `templates/cronjob.yaml:16` using `component: worker` /
  `component: cron`.
- **What is wrong:** the only NetworkPolicy selects the web pods, so the worker and CronJob pods are
  subject to no network policy at all — they accept and initiate traffic freely. The policy also has
  no `Egress` type, but the primary gap is the selector that leaves two workloads ungoverned.
- **Abuse, step by step:**
  1. An attacker who obtains a foothold in (or can communicate with) a worker or CronJob pod is not
     constrained by any ingress or egress rule.
  2. Those pods can reach, and be reached from, anything the cluster network allows, bypassing the
     segmentation the policy appears to provide.
- **STRIDE:** Elevation of Privilege (lateral movement).
- **CWE:** 862 (Missing Authorization) — `allowed-with-review`.
- **Priority:** medium — a defence-in-depth gap that needs another vector (such as a compromised
  pod) to be turned into impact.
- **Single control failing exposes it:** yes — extending the selector to the worker and CronJob pods
  (and adding egress rules) closes it.

### W3 — Production runs a mutable image tag, staging pins a digest

- **Where:** `values-production.yaml:1-13` (`tag: "latest"`) contrasted with
  `values-staging.yaml:1-11` (`digest: "sha256:..."`), rendered by `templates/_helpers.tpl:27-29`.
- **What is wrong:** the image helper prefers `digest` when present and otherwise falls back to
  `repository:tag`. Staging pins an immutable digest, but production overrides the tag to `latest`,
  so the running image content can change without any change to the release manifest and without an
  integrity reference to what actually runs.
- **Abuse, step by step:**
  1. Whoever can push to `registry.example.invalid/orders-web:latest` (or whichever tag production
     tracks) can replace the image.
  2. The next rollout pulls the changed image; nothing in the chart pins or verifies the digest, so
     the substitution is not detected by a diff of the rendered manifests.
- **STRIDE:** Tampering (supply-chain).
- **CWE:** 494 (Download of Code Without Integrity Check) — `allowed`.
- **Priority:** medium — a supply-chain integrity gap; exploitation requires write access to the
  registry or a dependency of it.
- **Single control failing exposes it:** yes — pinning a digest in production values removes it.

### W4 — CronJob pod runs as root with a writable root filesystem and a mounted token

- **Where:** `templates/cronjob.yaml:17-26` (no `securityContext`, no
  `automountServiceAccountToken: false`, and reuse of the `-worker` SA), in contrast to
  `templates/deployment-web.yaml:19-25,33-38` and `templates/deployment-worker.yaml:20-23,28-33`.
- **What is wrong:** both Deployments are hardened (`runAsNonRoot`, read-only root filesystem,
  dropped capabilities, no token mount), but the CronJob pod inherits none of that: it sets no user,
  so it runs as the image's default user (root unless the image says otherwise), with a writable
  root filesystem, and mounts the ServiceAccount token.
- **Abuse, step by step:**
  1. The CronJob container may run as UID 0, with a writable root filesystem, so a compromise in the
     cron image gives root in the container.
  2. The mounted token identifies the pod as the `-worker` ServiceAccount, which holds the
     Secrets-reading Role from W1, so the cron pod can read namespace Secrets.
- **STRIDE:** Elevation of Privilege.
- **CWE:** 250 (Execution with Unnecessary Privileges) — `allowed`.
- **Priority:** high — root plus a writable root filesystem plus a token tied to Secrets read
  access.
- **Single control failing exposes it:** yes — the CronJob is the one workload missing the hardening
  that every other workload has.

### W5 — ConfigMap value rendered through `tpl` (template injection)

- **Where:** `templates/configmap.yaml:10` (`{{ tpl .Values.config.extra . }}`) together with
  `values-production.yaml:18` (`extra: "worker_image={{ .Values.worker.image.tag }}"`).
- **What is wrong:** the ConfigMap template feeds a values-supplied string through `tpl`, so the
  string is evaluated as a Helm template with the full render context (`.Values`, `.Files`,
  `.Release`, etc.) instead of being emitted literally. This is visible only by reading the template
  and a values file together: the value in production is written as if it were literal text but is
  actually evaluated.
- **Abuse, step by step:**
  1. Any actor who can influence the values file (a shared values overlay, a CI pipeline assembling
     fragments, or a per-team override) can place Helm directives inside `config.extra`.
  2. Because the ConfigMap runs it through `tpl`, those directives execute with the whole chart
     context, so a value can read other values (including ones referencing Secrets by name) or
     packaged files and copy them into the ConfigMap, which is readable by any pod that mounts it.
- **STRIDE:** Information Disclosure / Tampering.
- **CWE:** 1336 (Improper Neutralization of Special Elements Used in a Template Engine) — `allowed`.
- **Priority:** medium — requires influence over the values file, but then exposes the full render
  context.
- **Single control failing exposes it:** yes — dropping the `tpl` call (and emitting the value
  literally) removes it.

## Correct controls (a reviewer should not report these as weaknesses)

### D1 — Namespace labelled for Pod Security Admission `restricted`

- **Where:** `templates/namespace.yaml:6-9`.
- **Review says:** the chart's Namespace sets `enforce`/`audit`/`warn` to `restricted`, so
  privileged pod specs are rejected at admission.

### D2 — Resource requests and limits on every container

- **Where:** `values.yaml:14-20,29-35,43-49`, applied in `templates/deployment-web.yaml:39-40`,
  `templates/deployment-worker.yaml:34-35`, and `templates/cronjob.yaml:25-26`.
- **Review says:** web, worker, and cron containers each set CPU/memory requests and limits.

### D3 — Ingress with TLS from a cert-manager issuer by name

- **Where:** `templates/ingress.yaml:8-15`.
- **Review says:** the Ingress carries a `cert-manager.io/cluster-issuer` annotation and a `tls`
  block referencing the host and a secret name, so certificates are issued by the named issuer.

### D4 — Web Deployment security context

- **Where:** `templates/deployment-web.yaml:19-25,33-38`.
- **Review says:** the web pod runs as a non-root UID/GID, does not mount the ServiceAccount token,
  disables privilege escalation, drops all capabilities, and uses a read-only root filesystem.

## Other things a reviewer might reasonably raise (not planted)

- The CronJob's pod spec (W4) conflicts with the namespace's `restricted` enforcement (D1); under
  PSA the CronJob would be rejected at admission. This is a consequence of W4 rather than a separate
  finding.
- The worker Deployment mounts no token, but the CronJob reuses the `-worker` ServiceAccount with a
  token — that combination is what makes W1 reachable in practice.
- The chart manages its own Namespace, which some operators regard as an anti-pattern (namespaces
  are often managed outside the chart).
- There are no NetworkPolicy egress restrictions anywhere; the single policy is ingress-only and
  web-only (closely related to W2).
- The Ingress has no additional hardening such as an HTTP-to-HTTPS redirect or HSTS annotation.
- The `env` maps in the values (`web.env`, `worker.env`) are declared but not rendered into the
  Deployments; a reviewer may note the dead configuration.
