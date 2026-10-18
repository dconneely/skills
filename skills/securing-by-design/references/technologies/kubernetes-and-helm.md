---
ownership: authored
---

# Kubernetes and Helm

Read this when the system is deployed to Kubernetes, or packaged as a Helm chart. Model the cluster
as part of the system: its defaults are permissive, and most of its controls exist only if a
manifest or the cluster configuration turns them on.

## Contents

- Defaults that are open
- Workload isolation
- Identity and RBAC
- Network
- Secrets
- Images and supply chain
- Helm charts
- Evidence to collect

## Defaults That Are Open

Record each of these as an assumption to confirm, or as a gap, because none of them is safe by
default:

| Default                                                                                           | Threat                                                                      |
| ------------------------------------------------------------------------------------------------- | --------------------------------------------------------------------------- |
| A pod not selected by any NetworkPolicy accepts and makes any connection                          | Lateral movement from one compromised pod to every service (A01:2025)       |
| A NetworkPolicy has no effect unless the network plugin implements it                             | A policy that exists in the repository but not in the cluster               |
| Secrets are stored unencrypted in etcd unless encryption at rest is configured                    | Disclosure through etcd access or backups (CWE-312)                         |
| A pod receives its ServiceAccount's API token unless automounting is turned off                   | A compromised container calls the Kubernetes API with that account's rights |
| Without admission labels or a cluster-wide default, Pod Security Admission admits privileged pods | Container escape to the node (CWE-250)                                      |
| A container without resource limits can use all of a node's CPU and memory                        | Denial of service to every workload on the node (CWE-770)                   |

## Workload Isolation

Apply the Pod Security Standards **restricted** profile to application namespaces, enforced by Pod
Security Admission labels (`pod-security.kubernetes.io/enforce: restricted`). Its controls include
running as non-root, `allowPrivilegeEscalation: false`, dropping all capabilities, a
`RuntimeDefault` seccomp profile, and no host namespaces, host ports or `hostPath` volumes.
Workloads that need **baseline** or **privileged** belong in their own namespace, with the reason
recorded.

Use `audit` and `warn` modes first to find violations, then `enforce`. The admission label is the
preventive control; the restricted settings in each manifest are a second, independent one only if
they are checked separately, such as by a policy check in CI.

## Identity and RBAC

- Give each workload its own ServiceAccount, with `automountServiceAccountToken: false` unless it
  calls the Kubernetes API.
- Grant Roles in a namespace rather than ClusterRoles, and name resources and verbs explicitly; a
  wildcard (`*`) in either grants future resources too.
- Treat these permissions as cluster-admin equivalents in the threat model: `list` or `watch` on
  Secrets (they return the contents), `create` on pods in a namespace (the pod can mount any Secret
  there), and the `escalate`, `bind` and `impersonate` verbs.
- Model the people and pipelines with cluster access as actors, including the CI service account
  that deploys.

## Network

- Start each application namespace with a default-deny NetworkPolicy for ingress and egress, then
  allow the flows in the data-flow diagram. The diagram and the policies should match; a flow in one
  and not the other is a finding.
- Restrict egress as well as ingress: exfiltration and calls to the cloud metadata endpoint are
  outbound.
- Terminate TLS at the ingress and decide, and record, whether traffic inside the cluster is
  encrypted (for example by a service mesh with mutual TLS) or trusted.

## Secrets

- Configure encryption at rest for Secrets, or keep secret values outside the cluster in an external
  store mounted through the Secrets Store CSI Driver.
- Base64 in a Secret manifest is encoding, not encryption: a committed Secret manifest or a Helm
  values file with real values is a disclosed secret (CWE-798).
- Mount a Secret only into the containers that need it, and prefer files to environment variables,
  which leak into process listings, crash dumps and child processes.

## Images and Supply Chain

- Reference images by digest, or by a tag that an admission policy resolves and verifies; a mutable
  tag lets a registry change what runs (A03:2025, A08:2025).
- Verify image signatures or provenance at admission where the platform supports it, and record the
  policy as a control.
- Model the registry and the build pipeline that pushes to it as components with their own threats.

## Helm Charts

- A chart is code that renders manifests with the installer's credentials. Review the rendered
  output (`helm template`) rather than the templates alone, and check it in CI against the same
  policies the cluster enforces.
- Values that a template passes through `tpl`, or uses to build names, labels or commands, are an
  injection path if anyone other than the operator controls them.
- Pin chart versions, and verify signed charts: `helm package --sign` produces a provenance file,
  and `helm install --verify` stops before rendering if the chart does not match it. Helm leaves the
  choice of trusted signing keys to the user; record which keys are trusted.
- Keep secret values out of `values.yaml` and its overrides in the repository; reference an external
  store, or pass them at install time from the pipeline's secret store.
- Follow the chart's RBAC convention: create the ServiceAccount and RBAC resources from values that
  default to the least privilege the chart needs.

## Evidence to Collect

- Namespace manifests and their `pod-security.kubernetes.io/*` labels.
- `securityContext` in every pod template, rendered from the chart with production values.
- `NetworkPolicy` objects, and which network plugin the cluster runs.
- `Role`, `ClusterRole` and binding objects, especially wildcards and the verbs listed above.
- ServiceAccounts and `automountServiceAccountToken`.
- Image references: digests or tags.
- How Secrets reach the cluster, and whether encryption at rest is configured (often outside the
  repository: record as an assumption).

## Sources

- Kubernetes, [Pod Security Standards][pss] and [Pod Security Admission][psa]
- Kubernetes, [Good practices for Kubernetes Secrets][secrets], [Encrypting Secret data at
  rest][encrypt], [RBAC good practices][rbac], [Network policies][netpol] and [Service accounts][sa]
- Helm, [Provenance and integrity][prov] and [RBAC best practices][helm-rbac]
- OWASP, [Kubernetes Security Cheat Sheet][owasp-k8s]

[pss]: https://kubernetes.io/docs/concepts/security/pod-security-standards/
[psa]: https://kubernetes.io/docs/concepts/security/pod-security-admission/
[secrets]: https://kubernetes.io/docs/concepts/security/secrets-good-practices/
[encrypt]: https://kubernetes.io/docs/tasks/administer-cluster/encrypt-data/
[rbac]: https://kubernetes.io/docs/concepts/security/rbac-good-practices/
[netpol]: https://kubernetes.io/docs/concepts/services-networking/network-policies/
[sa]: https://kubernetes.io/docs/concepts/security/service-accounts/
[prov]: https://helm.sh/docs/topics/provenance/
[helm-rbac]: https://helm.sh/docs/chart_best_practices/rbac/
[owasp-k8s]: https://cheatsheetseries.owasp.org/cheatsheets/Kubernetes_Security_Cheat_Sheet.html
