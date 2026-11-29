# Operational trust model for a forensic laboratory

## What the tool can support

The toolkit can calculate repeatable SHA-256 digests, record selected operator-supplied metadata, and flag when supplied files no longer match a saved manifest. The initial-review tool now omits the host's absolute file path from its report and does not invoke ffprobe unless the operator explicitly requests it.

These controls support a lab workflow; they do not independently establish provenance, authorship, acquisition time, authenticity, or legal admissibility. A digest is only as trustworthy as the process that created, protected, and verified the digest record.

## Minimum lab controls

1. **Controlled acquisition:** preserve the original media, work from a verified forensic copy, record who acquired it, when, from where, under which authority, and which write-blocking or acquisition method was used.
2. **Separate evidence storage:** retain originals and signed manifests in access-controlled, backed-up storage. Do not store sensitive evidence in a public repository or LinkedIn post.
3. **Operator and case records:** link each run to a lab case identifier and named operator in the lab's case-management system. Keep personal and case identifiers out of public example data.
4. **Independent verification:** verify the digest at intake and before/after analysis, using a separately protected manifest copy and a second authorised reviewer where policy requires.
5. **Tool identity:** record the toolkit release/commit, Python version, operating system, ffprobe version when used, and relevant configuration. Obtain code from the reviewed release; verify release checksums/signatures if provided.
6. **Safe handling of unknown media:** ffprobe is optional and opt-in. For unknown or hostile media, use a patched ffprobe inside a disposable, unprivileged, network-isolated VM/container with resource limits. Never treat a timeout as proof that a file is safe.
7. **Review before disclosure:** reports can still reveal filenames, timestamps, hashes, and media metadata. Treat them as sensitive case material; inspect and redact before sharing.
8. **Audit trail and retention:** store acquisition, verification, access, transfer, analysis, and export events in the lab's controlled audit system. Define retention, backup, and incident procedures.

## Stronger cryptographic trust (future work)

For tamper-evident provenance beyond file hashes, the next engineering step is to sign a canonical manifest with an asymmetric signing key (for example Ed25519) and verify it with a trusted public key. The lab must protect signing keys, identify which key belongs to which operator or service, revoke/rotate keys, and timestamp and retain signed records independently. Signing does not prove that operator-supplied facts are true or that acquisition was lawful; it proves only that the holder of a particular key signed those bytes.

A lab deployment should also pin and review dependencies, publish a software bill of materials, sign tagged releases, and document validation on representative systems. These measures require a defined release and key-management process; they are not claimed as implemented by this educational prototype.

## Scope and assurance statement

This repository change is a focused source-code hardening pass with regression tests. It is not a formal penetration test, secure-development certification, forensic validation, or legal opinion. Labs should conduct their own risk assessment and validation before operational use.
