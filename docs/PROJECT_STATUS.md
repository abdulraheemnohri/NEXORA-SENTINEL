# Project Status — NEXORA Sentinel

Last updated: 2026-12-05

## Current milestone

Safety kernel, durable self-family proposal review, capability evidence/maturity reporting, artifact integrity verification, cryptographic lifecycle event chaining, independent witness checkpoints, lifecycle-history regression diagnostics, and read-only terminal/web dashboards. This is still a governance/runtime foundation, not a completed autonomous agent.

## Implemented

- Fail-closed policy kernel, persistent emergency stop and hash-chained audit log.
- Evidence-gated lifecycle registry, signed Ed25519 approvals, append-only lifecycle/revocation/rollback records.
- Persistent budget ledger, review-only scheduler and tool proposal queue.
- WAL-safe signed SQLite backups, external trust-key verification, non-overwriting restore, independent witness receipts.
- Backup verification and restore reject symlink/non-regular backup or manifest leaf paths, verify a private snapshot against the signed digest/size/SQLite metadata, and restore from that exact snapshot to avoid a verify-then-reopen pathname race. Restore destinations are checked with `lstat` and published without replacement.
- Backup-first transactional migrations and recovery-copy workflow.
- Six provisional self-* domains; typed L0/L1 settings, deterministic proposals and durable append-only review records.
- Read-only terminal dashboard: overview, audit chain, proposals and capability registry. SQLite dashboard views open the database in read-only mode and do not initialize or mutate it.
- Read-only capability family evaluator: aggregates source-backed family membership, catalogue status, and verified evidence-ledger coverage; distinguishes missing evidence from evidence awaiting human authorization; exposes a CLI and GET-only dashboard endpoint without lifecycle promotion.
- Loopback-only GET web dashboard and JSON diagnostic endpoints; Host header is checked, mutation methods are rejected, and the server binds only to 127.0.0.1.
- Conservative YAML profiles, modular package structure and TLA+ lifecycle model.
- Built-in GitHub updater: checks the official main-branch commit, previews changed paths, summarizes Actions runs for the exact target SHA, and blocks installation on a known failed CI run. Explicit installation still requires confirmation, official origin, main branch, clean worktree and fast-forward-only history. It reinstalls the local package and attempts source rollback if installation fails. Separate Ed25519 update-manifest signing and verification commands bind repository/ref/commit/version and require an externally supplied trusted public key; a dedicated update-key generator creates non-overwriting key files with restrictive private-key permissions.
- New lifecycle, revocation and rollback events are appended to a SHA-256 chain in the same SQLite transaction; the verifier checks event order, source-row equality, chain continuity and post-activation coverage. Legacy event IDs are preserved as unverified watermarks bound into the chain genesis.
- Operator-driven Ed25519 lifecycle-chain checkpoints use the existing independent witness receipt format. Verification requires the latest signed checkpoint to match the current chain head; witness key/log storage must be separate from the registry. A local chain without an external checkpoint is not an independent trust anchor.
- Read-only lifecycle history and regression diagnostics replay existing lifecycle/revocation/rollback events and expose CLI plus GET-only dashboard output.
- Read-only settings inspection and validation CLI: missing files use safe L0 defaults; existing invalid files and unknown keys fail closed; no settings mutation or execution toggles are exposed.
- Durable explicit-write memory store with SHA-256 source fingerprints, deterministic AND-term retrieval, append-only record/event tables, tombstone deletion and legacy-store import; read-only search does not create missing storage.

## Explicitly incomplete

- Canonical capability source records 1–84 and meta-rules 1–15 have not been supplied.
- The 264×264 interaction matrix remains unknown/unpopulated.
- Interactive API/control plane is not shipped; the local web dashboard is read-only diagnostics only, including the new Runtime & Models page.
- LiteRT-LM integration is implemented as an optional managed CLI adapter with local `.litertlm` inventory and a gated Hugging Face repository import path (including `litert-community/Qwen3-4B-Thinking-2507`). Network downloads require a settings opt-in plus per-command confirmation; inference requires separate opt-in/confirmation. CPU is default, subprocesses are bounded and shell-free, Python presets and model-provided tools remain disabled. The broader autonomous agent inference/tool loop remains disabled. Trusted memory supports explicit local writes and deterministic provenance-verified lexical retrieval; no semantic/embedding retrieval or model-originated writes.
- Staging is not an OS-enforced sandbox; no tool or code execution is enabled.
- Self-* domains do not autonomously repair, learn into trusted memory, or evolve.
- Operator labels do not prove identity; local witness is not remote attestation.
- Android Debian/Pixel LiteRT-LM package, Hugging Face model download, model-load, CPU and GPU verification has not been performed. The requested Qwen3 4B model bundle is roughly 2.5 GB; device memory/storage suitability must be measured on target hardware.

## Next priorities

1. Continue the safety gate: harden backup creation's source/temp/manifest path handling, then perform actual off-device/off-administrator witness transfer and restore qualification. Current automated witness-copy tests prove same-host portability only; physical custody and cross-device behavior remain unverified.
2. Obtain the exact verbatim source for capability definitions 1–84 and meta-rules 1–15. Conversation-linked retrieval found a different 264-capability/45-rule specification and partial excerpts only; it is not a substitute. Canonical import remains blocked and no missing text may be inferred.
3. Define source-backed evidence expiry/revocation semantics before implementing evidence freshness monitoring.
4. Add a controlled, audited settings-change workflow only after defining per-setting authorization and rollback requirements.
5. Test read-only dashboard and CLI behavior on supported Linux and Android Debian terminals.
6. Design OS-enforced sandbox isolation before any execution feature.
7. Verify the official LiteRT-LM CLI and a small `.litertlm` model on Pixel/Android Debian; only then test Qwen3-4B-Thinking-2507 with measured resource/throughput results.

No merge or release is performed without owner approval.


## Update trust gate

The updater install path now requires a signed Ed25519 manifest verified against a separately provisioned public key, exact commit-SHA equality with GitHub main, successful exact-SHA CI, a clean worktree and fast-forward ancestry. No publisher key is embedded or assumed. A release signing workflow and independently distributed publisher key remain operator/release-process tasks.


## Evidence Freshness Intelligence v1

Implemented in the current development line:

- Evidence ledger schema v3 stores optional timezone-aware operator-declared `expires_at` metadata inside the record hash.
- Legacy schema v1/v2 evidence hashes are preserved; records without expiry remain UNKNOWN.
- Read-only freshness report distinguishes CURRENT, EXPIRED, UNKNOWN, UNVERIFIED and INVALID_METADATA.
- CLI, loopback web dashboard API and terminal dashboard expose the report.
- Reports disclose the 500-record display bound and whether coverage is complete.
- No canonical expiry policy is embedded; no freshness is inferred from creation time or evidence type.
- No automatic evidence invalidation, deletion, lifecycle transition, authorization or execution.

Verification status is determined by the exact-SHA GitHub Actions runs. See [EVIDENCE_FRESHNESS.md](EVIDENCE_FRESHNESS.md) for operator usage and limitations.


## Evidence Provenance Intelligence v2

Implemented in the current development line:

- Evidence ledger schema v4 stores optional source URI, source revision and collection timestamp fields in the record hash.
- Legacy evidence versions retain their original hash representation; missing provenance remains UNDECLARED.
- Read-only provenance inventory distinguishes DECLARED_COMPLETE, DECLARED_PARTIAL, UNDECLARED and UNVERIFIED.
- CLI, loopback web dashboard API and terminal dashboard expose the report.
- Operator declarations are not independent source authentication; remote revision resolution and change detection are not implemented.
- No evidence mutation, lifecycle transition, authorization or execution is performed by the report.

Exact-SHA workflow status must be checked before treating this milestone as verified. See [EVIDENCE_FRESHNESS.md](EVIDENCE_FRESHNESS.md).

## Atomic settings persistence hardening — 2026-11-19

- `Settings.save()` now serializes before touching the destination, writes a same-directory temporary file, applies owner-only POSIX permissions where supported, flushes and fsyncs file contents, atomically replaces the target, and fsyncs the containing directory on POSIX.
- Rejects symlink destinations (including dangling links) and existing non-file targets. Temporary files are cleaned after write/replace failures; a failed replacement preserves the previous settings file.
- Added regression tests for successful replacement/round-trip, replacement failure preserving the old file, temporary-file cleanup, symlink refusal, directory refusal, and POSIX mode 0600.
- Added `docs/SETTINGS_PERSISTENCE_SAFETY.md`. This does not add a settings editor or policy mutation surface; settings inspection remains read-only, L0 remains default, and scheduler/sandbox/network remain disabled by default.
- Commits: implementation `0fc0f71236af98eb0ed5585eca4aa86607f81051`; tests `173b2fb25362e27f7038453f83b85c71d7ce78ab`; documentation `c9e0b68b47700403527ab0501f579285e6864752`.
- Persistence-only verification at commit `f1d2649b2e41c9b0678a339fc3ffcfa43c6a11e9`: all five workflows passed (CI, Tests, Security, Build and Formal Verification). GitHub-hosted Linux executed Ruff, pytest, compileall, pip check, wheel build and TLC. This does not validate the later settings-diff preview changes below.

### Next task

After all exact-SHA workflows pass, define the reviewed per-setting authorization and rollback requirements before implementing a controlled settings-change workflow. Do not expose settings mutation until those governance rules are approved.

## Settings change preview and path hardening — 2026-11-19

- Added `nexora settings diff --config CURRENT --candidate PROPOSED`, a read-only comparison of validated settings files.
- Changed settings return `REVIEW_REQUIRED`, `authorization=NOT_EVALUATED`, and `apply_supported=false`; identical settings return `NO_CHANGES`. The CLI returns exit code 3 for a non-empty diff and never writes either file.
- No per-setting authorization matrix is assumed or fabricated. There is no settings apply command, policy mutation, feature enablement or autonomy increase.
- Settings inspection now uses `lstat()` and rejects symlink paths, including dangling symlinks, instead of treating an uninspectable/dangling path as absent defaults. Candidate settings use the same strict loader.
- Added tests for diff output, no-change behavior, invalid/missing candidate files, CLI non-mutation, and symlink rejection.
- README and `docs/SETTINGS_PERSISTENCE_SAFETY.md` document the preview-only contract.
- Current branch-head verification is pending after these additions; do not infer it from the earlier persistence-only run.


### Validation correction

The first workflow run for the settings-diff increment caught four Ruff F821 errors because the new tests had not imported `Settings` (run `44454809809`). The explicit import was added in commit `0d2d8ccec3b5dd591330f47bd9fac2a27a326240`. All five workflows then passed on that code/test commit: CI `44454875472`, Tests `44454875493`, Security `44454875533`, Build `44454875513`, and Formal Verification `44454875517`. CI/Tests/Security each report Ruff passed, compileall passed, and 346 pytest tests passed; Security also reports `pip check` passed. Build reports wheel creation passed; TLC model check passed. The only later commit is this documentation update (`902092e076ee7850870cff1e9219750e30fb3b5f`).


## Final testing preparation increment — 2026-11-19

- Added `.github/workflows/platform-qualification.yml` with Ubuntu and Windows hosted runners on Python 3.11 and 3.12. Each job runs dependency consistency, Ruff, the full pytest suite, compileall, wheel build and CLI/settings-diff help smoke tests.
- Added `scripts/qualify.ps1` for Windows PowerShell and `scripts/qualify.sh` for Linux/Debian. Both use an isolated `.venv`, install development/build dependencies and run the same core checks.
- Added `docs/TESTING_AND_QUALIFICATION.md` with Windows 10/11, Linux, Android Debian, backup/witness, settings non-mutation and manual device qualification checklists. Linked it from README.
- Hosted Windows CI is a current Windows runner, not exact Windows 10 hardware certification. Android Debian and physical independent witness custody still require the operator's devices.
- New platform matrix workflows have been added; exact results are pending. No final release readiness claim is made until they pass and manual blockers are resolved.


## Cross-platform test findings and fixes — 2026-11-19

- Initial Platform Qualification run exposed Windows-only failures: SQLite database connections were not explicitly closed before temporary backup/restore files were deleted (Windows `WinError 32`), and a signing-key test incorrectly treated POSIX permission bits as meaningful on Windows.
- Fixed backup SQLite connection lifetime through a helper that preserves transaction commit/rollback semantics and always closes the connection in `finally`; applied to inspection, backup and restore paths.
- Updated the update-signing key test to assert POSIX mode 0600 only on POSIX. On Windows, it checks key usability and documents inherited NTFS ACL requirements; no claim of automated Windows ACL verification is made.
- The first failing matrix run is retained as evidence. A corrected cross-platform matrix run is pending; do not count Windows as qualified until both Python versions and all CLI smoke steps pass.


### Follow-up CI correction

The first run after the Windows portability change stopped at Ruff because the new `contextmanager` import was out of order; the Windows pytest jobs had not yet validated that change. Import ordering was corrected in commit `909d8c85269992b9a9085a98fe467847dea8fdb4`. A fresh exact-head CI and platform matrix is required before accepting the fix.


### Second Windows permission-test correction

The corrected SQLite handle fix removed the prior backup/restore temp-file errors. The next Windows matrix run passed 343 tests and exposed one remaining platform-assumption in `tests/test_approval_key_lifecycle.py`: it asserted POSIX mode 0600 unconditionally. Updated the assertion to check POSIX mode only on POSIX and to check generated key readability/usability on Windows, where ACLs inherit from the parent directory. This does not certify Windows ACLs; operator verification with `icacls` remains required. The new test-only correction is commit `b4aee138a69a07d9f7881ad05d63cc165307721b`; exact-head matrix rerun pending.


## Read-only settings dashboard UI — 2026-11-19

- Added a Settings and Safety Controls panel to the local web dashboard with a responsive dark console layout suitable for desktop and mobile browsers.
- Added `GET /api/settings`, which reads and validates the configured settings file or reports safe built-in defaults when absent. Invalid/unreadable/symlinked configuration is reported as invalid; it is never silently replaced.
- The endpoint and dashboard remain GET-only and read-only. No settings apply form, policy mutation, feature activation or execution control was added. The existing `nexora settings diff` remains a preview only.
- Added tests for valid settings, invalid settings fail-closed behavior, dashboard panel rendering and absence of data-store creation.
- Settings path can be injected when creating the server for embedding/tests; default remains `config/settings.yaml`.


## Specification readiness audit — 2026-11-19

- Added `nexora spec-status`, a read-only aggregate for exact-source coverage,
  catalogue integrity, interaction-matrix coverage, precedence integrity and
  settings authorization readiness.
- Added `nexora settings policy-status` to report all settings without an
  approved per-setting authorization policy and the missing rollback controls.
- A policy file being present is not treated as approval; no policy schema or
  permission is inferred from arbitrary file contents.
- Missing capability IDs 1–84 and meta-rule IDs 1–15 remain explicitly missing.
- Unknown matrix pairs remain blocking; no family-level relationships or
  compatibility grants are fabricated.
- No settings mutation, policy mutation, autonomy increase, or execution path
  was added. See [SPECIFICATION_READINESS.md](SPECIFICATION_READINESS.md).


## Specification readiness audit — 2026-11-19

- Added `nexora spec-status`, a read-only aggregate for canonical source coverage,
  catalogue integrity, 40-family representation, 264×264 interaction coverage,
  precedence integrity and settings authorization readiness.
- Added `nexora settings policy-status` to report every current setting without
  an approved per-setting authorization rule and the required rollback controls.
- Added read-only web endpoints `GET /api/spec-status` and
  `GET /api/settings-policy`; both are rendered on the local dashboard.
- A settings policy file's presence or self-asserted approval fields are never
  treated as authorization. No policy schema, authority or rollback permission
  is inferred from unreviewed contents.
- Missing capability IDs 1–84 and meta-rule IDs 1–15 remain explicitly missing.
  Unknown interaction pairs remain blocking; no family-level relationships,
  symmetry, transitivity or compatibility grants are fabricated.
- No settings apply, policy mutation, capability activation, autonomy increase
  or execution path was added. The current defaults remain unchanged.
- Validation and CI are pending for the exact development-branch head.


## Read-only diagnostics additions — 2026-11-19

- Added explicit dependency graph reporting from declared `depends_on` edges,
  including strongly connected cycles and the number of unknown matrix pairs.
- Added `nexora governance-dependencies` and `GET /api/dependency-graph`.
- Added read-only `nexora audit-search` and `GET /api/audit-search`; both verify
  the entire audit hash chain and sequence before filtering by event, text or
  sequence window.
- Neither feature infers relationships, repairs audit history, enables
  capabilities or executes tools.
- Exact-head CI results must be checked for the current PR head before this
  increment is considered qualified.


## Verified audit search — 2026-11-19

- Added `nexora audit-search` with event, text, sequence-range and bounded
  result-count filters.
- Added loopback-only `GET /api/audit-search` and a dashboard search panel.
- Search verifies the complete SHA-256 audit chain and sequence continuity
  before returning results; invalid logs fail closed with no partial results.
- Missing logs are reported as `NOT_CONFIGURED`; no directory or log is created.
- Symlink and non-regular log paths are refused. Search is read-only and does
  not repair, rotate, truncate or rewrite audit history.
- Exact-head CI and platform qualification are pending for this increment.


## Proposal inspection — 2026-11-19

- Added `nexora proposals list` and `nexora proposals show` for stored
  self-family proposals and append-only human review history.
- The reader uses SQLite read-only mode and refuses missing, symlinked,
  non-regular or invalid stores without initializing storage.
- Operator-recorded `REVIEWED` labels are explicitly not treated as signed
  approvals, lifecycle promotion, policy authorization or execution grants.
- The stored payload digest is labeled recorded-but-not-recomputed because
  the current proposal table does not retain the original complete payload.
- Proposal review mutation and signed proposal approvals remain separate
  follow-up work; execution remains disabled.


## Source-backed family explorer — 2026-11-19

- Added `nexora family-map` and `GET /api/family-map` with a dashboard card.
- The report lists all 40 canonical family codes and shows names/counts only
  from source-backed catalogue records.
- Cross-cutting records are separate; conflicting source names are flagged.
- Missing capability IDs remain unassigned and unknown family values are
  counted rather than mapped by inference.
- No capability status, relationship, authorization or execution state changes.


## Structured proposal records API — 2026-11-19

- Added `GET /api/proposal-records` with bounded list and exact-ID lookup.
- The endpoint uses SQLite read-only mode and rejects duplicate/unknown query
  parameters, malformed IDs and invalid limits.
- Proposal review history remains display-only metadata; no signed approval,
  capability lifecycle transition, or execution grant is created.


## Witness key independence diagnostic — 2026-11-19

- Added `nexora witness-independence` to inspect backup, update and witness
  Ed25519 private keys without changing or exposing key material.
- Compares public fingerprints, file identity, resolved paths, parent
  directories and POSIX permissions where available.
- Explicitly does not claim different-host custody, remote witness operation,
  hardware-backed storage or independent human identity.
- Added tests for reused fingerprints, shared directories, symlinks and weak
  POSIX permissions.


## Signed trust-anchor rotation — 2026-11-19

- Added `nexora trust-rotate` to create an old-key-signed transition statement
  for backup, update or witness Ed25519 keys.
- Added `nexora trust-verify` to verify the statement against the existing
  pinned old public key and verify the embedded replacement key fingerprint.
- The workflow does not enroll the new key, change configuration, replace
  trust pins or activate a new key. Out-of-band operator confirmation remains
  mandatory.
- Added tests for valid transitions, wrong old pins, tampering, no-op rotation,
  output overwrite refusal, symlink refusal and CLI behavior.



## Expanded terminal diagnostics — 2026-11-19

- Extended the dependency-free TUI with read-only specification/matrix
  readiness, doctor diagnostics, source-backed family inventory, explicit
  dependency graph and settings authorization readiness views.
- Corrected the menu layout and added explicit view/exit numbering.
- Added regression coverage for all five views and for the invariant that
  the dashboard does not initialize the registry database.
- No settings, policy, lifecycle, capability, memory or execution mutation
  interface was added.
- Exact-head CI and cross-platform qualification are required before this
  increment is considered verified.



## Signed proposal-review attestations — 2026-11-19

- Added a separate Ed25519 proposal-review domain binding the stored immutable
  proposal fields, decision, exact evidence set, reviewer ID, expiry, nonce
  and enrolled key fingerprint.
- Added receipt-creation and quorum-recording CLI commands. Recording requires
  two to five distinct enrolled signer keys and distinct reviewer IDs to
  attest the same decision and evidence.
- Receipt nonce consumption and the immutable signed-review row share one
  SQLite transaction. Duplicate/replayed receipts and multiple signed-review
  records for one proposal are rejected.
- Proposal list/show, the structured proposal API and the terminal proposal
  view re-verify stored signatures, proposal digest and nonce ledger.
- A signed review remains review evidence only. It does not grant lifecycle
  approval, authorize settings/policy changes, activate capabilities or
  execute tools.
- Exact-head CI, security checks and cross-platform qualification remain
  required before this increment is considered verified.



## Read-only specification validator — 2026-11-19

- Added \`nexora spec-validate\` and \`nexora.spec_validation.validate_specification\`.
- Validates capability and meta-rule record shapes, exact integer ID ranges,
  duplicate IDs, canonical family/status vocabulary, declared missing ranges,
  immutable meta-rule flags, interaction-matrix dimensions and precedence.
- Any declared matrix entry must reference two source-backed IDs and contain
  a source reference plus a SHA-256 evidence fingerprint.
- Duplicate JSON keys, symlinks, non-regular paths and malformed JSON fail
  validation. The command never repairs, imports or rewrites source artifacts.
- Distinguishes \`VALID_PARTIAL_BLOCKED\` from \`INVALID\`; structural validity
  does not imply source completeness, governance approval or execution authority.



## Optional Litestar local diagnostics API

- Added \`nexora api --port 8765\` using an optional Litestar/Uvicorn dependency
  group; the default installation remains lightweight.
- Added GET-only \`/healthz\` and \`/api/v1/\` routes for system status,
  specification readiness/validation, source capability inventory and
  proposal review history.
- The launcher binds explicitly to \`127.0.0.1\`, fixes the Host allowlist to
  loopback names, rejects symlink/non-directory data roots, and provides no
  mutation or execution handlers.
- API responses carry explicit read-only and disabled-control fields.
- This is intentionally not a LAN/public API and is not a control/authorization
  surface. Integration tests exercise read methods, blocked POST, and
  no-storage-creation behavior.



## Provider registry and model catalogue

- Added a deterministic metadata-only provider registry with a source-backed
  LiteRT-LM text-generation descriptor.
- Added strict schema validation for \`config/models.yaml\`, duplicate model
  ID rejection, provider/format/modality qualification, relative artifact
  path containment and symlink rejection.
- When an operator supplies SHA-256, the catalogue computes and compares it.
  Missing hashes remain UNVERIFIED; hash equality is not treated as a
  publisher signature or execution approval.
- Added \`nexora providers\` and \`nexora models catalog\` inspection commands.
- Added GET-only \`/api/v1/providers\` and \`/api/v1/models\` routes.
- Provider selection and model inventory remain metadata only. No automatic
  provider execution, model loading, download, inference or tool invocation
  is introduced.


## Cross-process audit and emergency-stop serialization — 2026-11-20

- Added a shared POSIX/Windows advisory sidecar-lock helper. It rejects observed
  symlink and non-regular lock paths; runtime lock files remain persistent and
  are excluded from Git.
- Audit appends now hold one lock across chain verification, sequence allocation,
  append, flush and fsync. This prevents cooperating writers from allocating the
  same sequence or forking the hash chain.
- Kill-switch direct operations and the CLI's combined state-plus-audit
  transitions now share a per-marker lock. Resume records its decision before
  marker removal; if the audit append fails, the marker remains engaged.
- The signed witness stream and recovery-history writer now use the shared lock
  helper instead of a duplicated private implementation.
- Added regression coverage for 80 concurrent audit records across four spawned
  processes, a forced kill/resume interleaving, and POSIX symlink lock refusal.
- Threat-model notes now explicitly state that these are advisory locks for
  cooperating processes, not protection against direct writes, lock-file
  deletion, privileged tampering or non-cooperating writers.

**Code commits:** `88d913f7e51b1e8069ce7732a957bc1f0b77116f`,
`c0c262e1b7055aa4750b4aa7c6f9bd7274de2ff6`,
`f02af6a9b50afdfc8387e6b72a63944dd2a4bd2b`,
`449ba468212240597822cec765a27d84aa271357`.

**Exact code-head verification** (`449ba468212240597822cec765a27d84aa271357`):
- Tests workflow: Ruff passed; pytest **484 passed in 29.02s**; compileall passed.
- Security workflow: pip check reported no broken requirements; Ruff passed;
  compileall passed; pytest **484 passed in 31.15s**.
- Build workflow: `python -m build` succeeded.
- Formal Verification workflow: TLC lifecycle safety model check succeeded.
- Initial CI attempts exposed a stale private-lock import and one Ruff import
  ordering issue; both were fixed before the successful exact-head runs.

**Repository state:** PR #1 was already merged into `main` on 2026-11-18
(merge commit `5667510fd14797da68e369f3bbb4fd124e0ba3de`), so it cannot be kept
open or used as an active review target. This increment is in draft PR #22,
stacked on PR #21. No open GitHub issues were found during this run.

**Not verified:** this stacked PR did not trigger the main-targeted
Windows/macOS platform-qualification matrix. No Windows/macOS execution,
Android device test, or on-device recovery test was performed. No execution
capability or higher autonomy level was enabled.

**Next priority:** recover the exact original capability definitions 1–84 and
meta-rules 1–15 from the user's source messages before importing them. The
source-recovery lookup identified the original message headings and ID ranges,
but did not return the complete source text; see `docs/SOURCE_RECOVERY.md`.
Do not fabricate or import summaries as canonical definitions.

## Audit state-file path hardening — 2026-11-21

- Added a shared regular-file opener that checks the leaf path before and after
  opening, rejects symlinks and non-regular files, and compares the opened
  descriptor identity with the path identity. POSIX uses `O_NOFOLLOW` where
  available; other platforms use pre/post metadata checks.
- Audit log initialization no longer follows a symlink or changes permissions
  on its target. Audit reads and the read-only audit-search endpoint use the
  checked descriptor.
- Audit append now verifies the chain, allocates the next sequence and appends
  through one checked descriptor. The audit file is not silently recreated if
  it disappears after initialization. Sequence continuity is verified before
  a new record is appended.
- Preserved the established fail-closed `RuntimeError` contract for corrupt
  audit data, so resume cannot clear the kill marker when the audit is invalid.
- Added regression tests for symlinked audit destinations, path replacement
  with a symlink, non-regular destinations and unchanged symlink targets.
- The first exact-head attempt (`adf54072f040986fe061d01f6a463655877a2bf9`)
  exposed two regressions: corrupt JSON surfaced as `ValueError` instead of
  the established `RuntimeError`. Corrected in
  `4e050a8987b5c778e5e541ae9af173dce2c3e3a2`.

**Exact code-head verification** (`4e050a8987b5c778e5e541ae9af173dce2c3e3a2`):
- Tests workflow: Ruff passed; pytest **487 passed in 29.00s**; compileall passed.
- Security workflow: pip check, Ruff, compileall and pytest **487 passed in 31.19s**.
- Build workflow: wheel build passed.
- Formal Verification workflow: TLC lifecycle safety model check passed.
- [Tests run](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/44859768580), [Security run](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/44859768708), [Build run](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/44859768575), and [Formal Verification run](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/44859768573).

**Not verified:** Windows/macOS execution of the new regular-file helper,
Android Debian installation, physical-device recovery or cross-device witness
custody. The stacked PR does not trigger the main-targeted platform matrix.

**Specification blocker:** a fresh prior-conversation lookup again returned
only the original section headings and ID ranges for capability definitions
1–84 and meta-rules 1–15, not the exact source text. No canonical records were
invented or imported. The source-recovery blocker remains documented in
`docs/SOURCE_RECOVERY.md`.

**Next safety task:** apply checked regular-file opening and descriptor-bound
verification/appends to the signed independent witness log and legacy witness
stream. These still use path-based `touch()`/`open()` operations. Keep
execution disabled and autonomy at L0/L1.

## Signed and legacy witness file hardening — 2026-11-22

- The Ed25519 `IndependentWitness` now creates and opens its receipt log through
  the shared checked regular-file helper. Symlink and non-regular leaf paths are
  rejected; POSIX file permissions are applied to the opened descriptor.
- Signed witness verification reads through a checked descriptor. Attestation
  holds the witness sidecar lock across chain verification, sequence allocation,
  signing and append, and uses the same checked descriptor for verification and
  writing rather than reopening the pathname.
- The legacy local `Witness` stream now uses the same checked-file boundary and
  a cross-process sidecar lock for append. This legacy stream remains a local
  hash receipt, not a cryptographically signed or remote witness.
- Added seven regression tests covering signed-log symlink creation, symlink
  replacement on append, symlink verification, non-regular destinations,
  40 concurrent signed receipts, legacy symlink refusal and 40 concurrent
  legacy appends.
- The first CI attempt found Ruff TRY004 on the new invalid-event-type guard.
  The guard now raises `TypeError` and the corrected code was rechecked.

**Code commits:** `9f775eeaaa1850557595e45779051bff2f575843` and
`5d8adc13dba3e4f78e5542402ec086245aa1de62`.

**Exact code-head verification** (`5d8adc13dba3e4f78e5542402ec086245aa1de62`):
- Tests workflow: Ruff passed; pytest **494 passed in 27.72s**; compileall passed.
- Security workflow: pip check reported no broken requirements; Ruff and
  compileall passed; pytest **494 passed in 33.16s**.
- Build workflow: `python -m build` succeeded.
- Formal Verification workflow: TLC lifecycle safety model check succeeded.
- [Tests](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/44982414744),
  [Security](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/44982414796),
  [Build](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/44982414831),
  and [Formal Verification](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/44982414810).

**Not verified:** Windows/macOS platform execution, Android installation/device
recovery, parent-directory tampering, remote witness custody or hardware-backed
key custody. The new path helper protects the leaf file path and cooperating
writers; it is not an OS isolation boundary or protection against a privileged
attacker controlling the host.

**Specification recovery status:** targeted conversation-linked retrieval now
confirms the original user messages and returned the exact first capability
(Self-Explaining through Self-Reflecting) and meta-rule 1 (Proposal, not mutation).
The recovered capability excerpts cover IDs 1–6. The complete verbatim set for capabilities
1–84 and meta-rules 1–15 has not yet been assembled and checked into a source
artifact. No partial summary or inferred definition has been imported into the
canonical catalogue.

**Next safety task:** harden the recovery-history JSONL writer and reader, which
still use direct path-based opens for the history and witness receipt streams.
Then continue exact-source recovery in bounded, source-verifiable chunks.
Keep autonomy at L0/L1 and execution disabled.


## Recovery-history path and receipt-snapshot hardening — 2026-11-23

- Recovery-simulation history writes now use the shared checked regular-file opener while holding the persistent history sidecar lock. The signed witness destination is validated/initialized before a history row is written; successful history appends are flushed and fsynced.
- Recovery-history reads now hold the same history lock and read through one checked descriptor. A missing history file remains an empty history; symlink and non-regular leaf paths fail closed.
- Added `verify_witness_chain_event_hashes`: it verifies the full Ed25519 receipt sequence, predecessor hashes, signer fingerprint and signatures while collecting `recovery_simulation` event hashes from the same locked, checked descriptor pass. The previous verify-then-reopen receipt-path race is removed.
- History rows must be JSON objects with a dictionary event and matching string SHA-256 digest. Only hashes present in the verified signed receipt snapshot are returned as trusted events; unwitnessed rows remain excluded.
- Added four regressions for symlinked history/receipt paths on read and write. Tests assert the symlink targets remain unchanged and a symlinked receipt destination does not create a history row.
- Code commit: `c7d62f2562336b53970a32787ac73c5cf48f925c`.
- Exact-code-head CI: Ruff passed; pytest **498 passed** in Tests and Security; compileall passed; Security `pip check` passed; wheel build passed; TLC formal verification passed. See [Tests](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45106209833), [Security](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45106209824), [Build](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45106209915), and [Formal Verification](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45106209827).
- Not verified: Windows/macOS execution of these paths, Android Debian/device recovery, parent-directory tampering, privileged/non-cooperating writers or independent remote witness custody. Advisory locks coordinate cooperating processes only; checked leaf-file descriptors are not an OS isolation boundary.

**Next safety task:** qualify lifecycle-chain and independent-witness checkpoint backup/recovery, including interrupted and cross-device recovery procedures. Then resume exact-source recovery. Keep autonomy at L0/L1 and execution disabled.


## Signed backup verification and restore snapshot hardening — 2026-11-24

- `verify_backup` now opens the backup and manifest through the shared checked regular-file helper. Symlink and non-regular leaf paths fail closed.
- The database is copied from the already-open descriptor into a private temporary snapshot. The signed manifest, digest, byte count and SQLite metadata are checked against that snapshot.
- `restore_backup` consumes the exact verified snapshot rather than reopening the original backup path after verification. This closes the verify-then-reopen pathname substitution window.
- Restore destination detection uses `lstat`, including dangling symlinks, and publication remains atomic/no-replace.
- Added four regression tests for symlinked backup/manifest paths, dangling-symlink restore destinations and backup-path replacement between verification and restore.
- Code commit: `cc4c8bf42bd443f05b1705b170a01e0a7ca345cb`; regression tests: `d8637860b644c52d46f9393a98e8e8e5f3ac7769`; Ruff import correction: `874212e05b9737564baf8a15d24852cf041ff37b`.
- Exact-head CI on `874212e05b9737564baf8a15d24852cf041ff37b`: Ruff passed; pytest **502 passed** in Tests and Security; compileall passed; Security `pip check` passed; wheel build passed; TLC lifecycle model check passed.
- [Tests](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45317366960), [Security](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45317367113), [Build](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45317367061), and [Formal Verification](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45317367644).
- Not verified: Windows/macOS execution of the new backup-path code, actual off-device witness custody, Android restore, privileged parent-directory tampering or hardware-backed key custody. The automated witness-copy test remains same-host only.
- The first test workflow on commit `d8637860b644c52d46f9393a98e8e8e5f3ac7769` failed at Ruff because the contextmanager import was duplicated. The duplicate was removed in `874212e05b9737564baf8a15d24852cf041ff37b`; the corrected exact-head workflow suite passed.

**Next task:** obtain the exact original capability/meta-rule source text before canonical import; separately schedule physical off-device witness qualification when two independently controlled storage environments are available. Do not infer source definitions or claim same-host tests prove independent custody.


## Backup creation source and staging hardening — 2026-11-25

- create_backup opens the source database through the shared checked regular-file helper and rejects symlink/non-regular leaf paths.
- The source descriptor identity is checked around read-only SQLite pathname operations. The online SQLite backup API remains in use so committed WAL data is retained.
- Destination and manifest preflight uses lstat, including dangling symlinks.
- Temporary database and manifest artifacts are created inside a private staging directory with exclusive creation and O_NOFOLLOW where supported.
- Temporary artifacts remain descriptor-checked, are flushed before publication, and are published with the existing no-replace mechanism.
- Failure cleanup removes published files only when the path still identifies the retained descriptor inode.
- Added five regressions for symlinked/non-regular source paths, dangling destination/manifest symlinks, and source-path replacement before SQLite snapshotting.
- Implementation commit: [d233eaafd0eac95acb75869ad8aaf543f39dddd9](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/d233eaafd0eac95acb75869ad8aaf543f39dddd9).
- Ruff correction commits: [a59724d861af55458d2fd54f8d52e94127f3a344](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/a59724d861af55458d2fd54f8d52e94127f3a344) and [5da843ee708f984d3141efded9906a8972601d0d](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/5da843ee708f984d3141efded9906a8972601d0d).
- Exact branch-head verification on 5da843ee708f984d3141efded9906a8972601d0d:
  - Ruff: passed.
  - Tests workflow: **507 passed in 29.47s**.
  - Security workflow: **507 passed in 30.72s**; pip check reported no broken requirements.
  - Python compileall: passed in Tests and Security.
  - Wheel build: passed.
  - TLC lifecycle formal verification: passed.
- Workflow evidence: [Tests](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45540629747), [Security](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45540629716), [Build](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45540629763), [Formal Verification](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45540629726).
- Initial CI attempts caught an invalid context-manager form and then Ruff SIM117; both were investigated and corrected in the two follow-up commits above. All four workflows passed on the final exact code head.
- Not verified: Windows/macOS qualification of these changes, Android/device backup execution, physical off-device/off-administrator witness custody, parent-directory manipulation or privileged-host attacks. The new source identity checks narrow but do not eliminate a same-user swap-and-restore race because stdlib sqlite3 opens source databases by pathname.

**Next blockers and work:**
1. Perform off-device/off-administrator witness transfer and restore only when two independently controlled storage environments, keys and administrators are available. Same-host tests are not independent-custody evidence.
2. Qualify backup creation and restore on Windows/macOS and Android Debian/device targets. This PR is stacked on PR #21; the main-targeted platform matrix is not triggered for this stacked base.
3. Recover the exact original capability definitions 1–84 and meta-rules 1–15 before canonical import. Existing partial excerpts and the separate 264/45 source lead are not substitutes.
4. Keep autonomy at L0/L1, execution disabled, and unknown interaction relationships blocked/escalated.


## Capability-source provenance correction — 2026-11-25

- A fresh targeted conversation-context retrieval confirms a separate user-supplied “Self-Terminal AI — Complete Project Specification,” described as 264 capabilities and 45 meta-rules, but did not return its exact message body. A targeted follow-up search for that verbatim body returned no matching conversation.
- The retrieval does not authenticate the previously cited separate “Expanded Self-Capability Set” and “Extended Self-Capability Set (Addendum II)” messages as user-supplied source documents.
- Earlier partial transcriptions of capabilities 1–6 and meta-rule 1 are not independently authenticated against the original user message and must not be treated as canonical source.
- Exact, verifiable source text for capabilities 1–84 and meta-rules 1–15 remains blocked. No records were imported or inferred. See the provenance correction in docs/SOURCE_RECOVERY.md.
- Required input: an export, attachment or verbatim text of the original source containing the exact records and rules. Canonical import remains disabled pending source verification and separate human approval.


## Backup signing-key path hardening — 2026-11-26

- Key loading uses the shared checked regular-file opener, descriptor-based POSIX private-key permission checks, and bounded reads for PEM files.
- Key-pair creation rejects identical paths and pre-existing leaf paths (including dangling symlinks), uses exclusive/no-follow creation where supported, flushes through retained descriptors, and checks file identity before returning.
- Failure cleanup removes only files that still match retained descriptors, avoiding deletion of a replaced path.
- Added seven regression tests for symlinked private/public loaders, private-key permissions, oversized public-key files, identical output paths, dangling public symlinks and cleanup after a private-path replacement.
- Local checkout/testing was unavailable in this run because the execution environment could not resolve GitHub. CI will be used as the full-suite verification source; do not treat local tests as executed.
- Next: verify final branch-head CI and continue independent witness/platform qualification.


## Backup signing-key path hardening — 2026-11-26 (verified)

- Private and trusted public key files are opened through the shared checked regular-file helper; symlink/non-regular leaf paths fail closed.
- Private-key mode bits are checked from the opened descriptor on POSIX, and both PEM reads are bounded to 64 KiB.
- Key-pair creation rejects identical normalized output paths and pre-existing destinations, including dangling symlinks. Files are created exclusively, with no-follow/binary flags where supported, written and flushed through retained descriptors, and checked against their path before success.
- Failure cleanup unlinks only paths still identifying the descriptors created by this operation. A replacement path is left untouched.
- Added seven regressions: private/public key-loader symlink rejection, descriptor-based private permissions, oversized public-key rejection, same-path rejection, dangling public symlink preservation, and cleanup after private-path replacement.
- Exact code commit: \`a0aa53616f44f15243f907fc686e1ba23ae668b7\`.
- [x] Ruff passed.
- [x] Tests workflow: **514 passed in 28.12s**.
- [x] Security workflow: **514 passed in 28.02s**; pip check clean.
- [x] Compileall passed.
- [x] Wheel build passed.
- [x] TLC lifecycle safety model check passed.
- Workflow evidence: [Tests](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45747813817), [Security](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45747813950), [Build](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45747813800), [Formal Verification](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45747813791).
- Local repository checkout was unavailable because the environment could not resolve \`github.com\`; full-suite verification was therefore performed by the repository's GitHub Actions workflows, not local execution.
- Limitations: parent-directory/privileged-host attacks, OS-specific key custody and Windows/macOS/Android qualification remain unverified. Private keys remain unencrypted PEM files; restrictive local permissions are not equivalent to hardware-backed or independently administered key custody.
- Next: review key rotation and recovery procedures, then qualify independent witness custody and target platforms.



## Trust-rotation statement file hardening — 2026-11-27 (verified)

- Trust-rotation old private keys, replacement public keys, trusted old public pins and manifests now use bounded checked regular-file descriptor reads; symlink/non-regular leaf paths fail closed.
- POSIX private-key mode bits are checked from the opened descriptor. Reads compare opened-file identity and metadata before and after reading, and verification consumes the captured byte snapshot without reopening the pathname.
- Rotation statement output uses exclusive/no-follow creation where supported, retains the descriptor through flush and identity checks, and attempts failure cleanup only if the current path still identifies the created file.
- A signed rotation statement remains a proposal: it does not enroll a replacement, change trust pins, activate a key or authorize execution.
- Added six regressions for symlinked key inputs, private-key permissions, non-regular/oversized manifest inputs, path replacement during manifest read and replacement-path preservation on write failure.
- Final code/test head: `525cd19e094ad997e5ef7df37856f8a12ea1e584`.
- [x] Ruff passed.
- [x] Tests workflow — **520 passed**.
- [x] Security workflow — **520 passed**, pip check clean.
- [x] Compileall passed.
- [x] Wheel build passed.
- [x] TLC lifecycle model check passed.
- CI evidence: [Tests — 45937133480](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45937133480), [Security — 45937133529](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45937133529), [Build — 45937133482](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45937133482), [Formal Verification — 45937133527](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/45937133527).
- Initial CI attempts exposed Ruff import-ordering errors and a regression assertion that expected a different fail-closed error code. Both were investigated and corrected; the final four workflows passed on the code/test head.
- Local checkout and test execution were unavailable in this run. The evidence above is from GitHub-hosted Actions, not local execution.
- Limitations: parent-directory and privileged-host manipulation, independent key custody, OS/device qualification and actual trust-pin activation/recovery remain unverified.
- Next: review the shared approval-key file boundary and key revocation/compromise recovery semantics.


## Shared approval-key read-boundary hardening — 2026-11-28

- `load_public_key` and `load_private_key` now read PEM material from the same checked regular-file descriptor. Symlink and non-regular leaf paths fail closed through the shared `open_regular_file` helper.
- Both key types have a 64 KiB input bound. Private-key POSIX permission bits are checked with `fstat` on the opened descriptor.
- The reader compares descriptor identity and metadata before/after reading, then checks that the path still identifies the opened file. Observed in-place mutation or pathname substitution fails closed.
- Added six regression tests for public/private symlinks, non-regular public-key paths, private-key permissions, oversized PEM inputs and replacement of the public-key path during a read.
- Implementation commit: `fec2e1302b26c031f9d22b28c6a5cdc7b5a37379`.
- Regression-test commit: `eb20958ed03d547fe21a4b36f721555c95880ce5`.
- CI runs on the exact test head `eb20958ed03d547fe21a4b36f721555c95880ce5` were created but remained queued at the time of this status update: [Security — 46104580680](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/46104580680), [Formal Verification — 46104580687](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/46104580687), [Build — 46104580699](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/46104580699), [Tests — 46104580733](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/46104580733). No passing result is claimed for this head yet.
- No local checkout or local pytest/Ruff/compileall execution was performed in this connector-based run. Await the exact-head GitHub Actions results before treating the increment as verified.
- Key-pair creation and the legacy `generate_signing_key(overwrite=True)` output path still require a separate descriptor-safe creation/overwrite review. This increment hardens key loading only.
- The read checks protect the leaf path and observed file mutation; they do not protect against privileged host compromise or an attacker controlling parent directories. POSIX mode bits are not equivalent to hardware-backed or independently administered key custody.

**Next task:** harden approval-key generation and overwrite behavior without deleting replacement paths; then review recovery-authority compromise/revocation semantics. Keep trust enrollment, privilege expansion and ENABLED lifecycle transitions human-gated.


## Approval-key generation and overwrite hardening — 2026-11-28

- Approval signing-key and keypair outputs now use the shared checked regular-file opener with exclusive creation, no-follow behavior where supported, descriptor-bound writes, descriptor-based POSIX mode enforcement, fsync, and post-write path identity checks.
- Existing destinations, including dangling symlinks, are rejected before output creation. Keypair path equality uses normalized absolute lexical paths.
- The legacy generate_signing_key overwrite argument remains accepted for API compatibility but overwrite=True now fails closed with key_overwrite_disabled_use_new_path. Key replacement must use a new path and the explicit trust-rotation process; in-place private-key truncation is disabled.
- Keypairs publish the non-secret public file first, then the private file. A later failure may leave an orphaned public file. Failed outputs are not removed by pathname cleanup because a replacement could be unlinked; incomplete outputs require explicit operator inspection.
- Added five regressions covering overwrite refusal and preservation, dangling symlink refusal, and replacement-path preservation during single-key and keypair writes.
- Implementation commit: 0f1b3eb86532f699ebc1d2e991b8bba3d4b68f55. Status log commit: 9b7334d3650e00ccb9fe24934b9471a9cb453609. Compatibility correction preserving private_key_already_exists: 27217f6da2ed271597dbc32d1d342c5530447c90.
- Exact code/test head: 27217f6da2ed271597dbc32d1d342c5530447c90. Its Tests, Security, Build and Formal Verification runs were created but were still queued at the time of this status update. No passing test, lint, compile or packaging claim is made for this head.
- The prior 520-test evidence applies to the earlier trust-rotation code head 525cd19e094ad997e5ef7df37856f8a12ea1e584, not to the approval-key read/generation changes now in this branch.
- No local checkout or local Ruff/pytest/compileall execution was available in this connector-based run. Await exact-head GitHub Actions results.
- Limitations: parent-directory and privileged-host attacks, OS-specific ACL/key custody, and Windows/macOS/Android qualification remain unverified. Failed creation can leave a partial file; no automatic cleanup is attempted to avoid deleting a replacement.
- Next: verify all queued exact-head workflows, then review ApprovalReceiptStore database path/locking and revocation/compromise recovery semantics. Keep trust enrollment, key activation, privilege expansion and ENABLED transitions human-gated.


## Approval-key CI failure diagnosis and regression expectation correction — 2026-11-29

- Exact-head PR merge-check run for commit `67cd522fdf61f1dd414b4e7cbbc1a6e3a4a24c07` (merge ref `999707225cf45668242dfb4297d54c81ede7eda7`) reported 529 passed and 2 failed in the full test suite. Ruff, compileall, pip check, Build and TLC passed in the failed run pair; pytest failures were assertion-message expectations only, not functional/security regressions.
- The public-key replacement-read regression expected `public_key_path_changed`, while the established fail-closed implementation emits `public_key_changed_during_read`. Updated the test to assert the actual established error.
- The dangling-symlink output regression expected `key_output_already_exists`, while the legacy single-key API intentionally emits `private_key_already_exists`. Updated the test to preserve compatibility.
- Test correction commit: `17c70493473c230a695568e77e6e5d6b9916ab00`. No implementation code or safety policy was changed.
- The exact corrected branch-head CI recheck is pending; no passing status is claimed yet for the corrected head.
- Next: complete exact-head verification, then inspect ApprovalReceiptStore database path/locking and concurrent revocation/receipt-consumption behavior.



## ApprovalReceiptStore database path and revocation serialization hardening — 2026-11-30

- Approval receipt-store database initialization/opening now uses the checked regular-file helper and rejects symlink/non-regular database leaf paths.
- On POSIX, the store requires restrictive 0600 database permissions; existing permissive files are hardened through the opened descriptor.
- The database descriptor remains open across the SQLite connect and setup sequence, with post-connect leaf identity checks to detect observed substitution. This narrows, but does not eliminate, pathname races because SQLite still opens the database by pathname.
- Receipt verification now begins an immediate SQLite transaction before querying active trust, then validates the signature and inserts the one-time nonce in the same serialized transaction. This prevents a cooperating concurrent revocation from changing trust between the active-key read and receipt consumption.
- Added five regression tests for symlink/non-regular database rejection, restrictive POSIX database permissions, database path substitution during connect, and concurrent revocation/receipt-verification serialization.
- Implementation commit: [c325652](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/c325652eaefaded53bd3b141876431419a4e091c); tests/import commits: [eb70397](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/eb70397cae32d712865922eb83fbfeb89dd86900) and [5b5ffa9](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/5b5ffa9dc2cfc520eb94f4bc7c8a426d6ff485cd).
- [x] Exact-head Ruff and pytest verification — **537 passed** in both Tests and Security.
- [x] Exact-head compileall and dependency check — Ruff, compileall and pip check passed.
- [x] Exact-head wheel build and TLC lifecycle verification — both passed.
- Previous corrected head `26c18e2f532e1a20728ae1de0b4018fb37edd626` was verified: Tests **531 passed in 30.52s**; Security **531 passed in 30.48s**; Ruff, compileall, pip check, wheel build and TLC passed. Those results do not verify this new increment.
- Limitations: descriptor/path identity checks cannot eliminate same-user swap-and-restore or parent-directory/privileged attacks; Windows ACL qualification and platform/device testing remain outstanding.

Next: wait for exact-head CI and inspect failures before further changes. Keep execution disabled, autonomy L0/L1, trust enrollment human-controlled and PR #22 open/draft/unmerged.



### CI correction — approval-store concurrency regression (2026-11-30)

- Exact code/test head `c841ab006580c76349c13ec27c89724543b214c9` failed Ruff in both Tests and Security because the new concurrency test used two broad `except Exception` handlers (BLE001). Build and TLC passed on that head.
- Narrowed both test handlers to `ApprovalError`, `sqlite3.Error`, and `RuntimeError`; no production code or policy was changed.
- Correction commit: [16d75b2](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/16d75b20ab18387065ac6ef1cb686a36f1f19f42).
- [ ] New exact-head Tests and Security pass.
- [ ] New exact-head Build and TLC pass.
- CI on the corrected code/test head is pending. The previous head's test/security failures remain recorded, and their results are not counted as passing evidence.



### CI failure and compatibility correction — shared registry databases (2026-11-30)

- The exact head `752d30056e66ca084d9303ba466ff949c4d79d70` passed Ruff, compileall, pip check, Build and TLC, but the Security pytest job failed: **52 tests failed and 484 passed**. The failure was that existing shared `registry.sqlite3` files created by `CapabilityRegistry` commonly had broader POSIX mode bits, so the new approval-store boundary rejected the shared database used throughout the project.
- Corrected the security behavior to restrict the opened database descriptor to mode 0600 on POSIX instead of rejecting an existing database solely for permissive mode bits. The descriptor is checked and hardened before SQLite connection; the path-identity check remains.
- Replaced the permission regression with a test that verifies existing permissive mode is tightened to 0600. Symlink/non-regular paths and observed substitution remain rejected.
- Production correction: [bb7d5af](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/bb7d5af7c5efb322b8979be5e0cf1f36fd3bc332); test correction: [db1bb79](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/db1bb79c2e4a05390dd0f517b0b486147977f149).
- [ ] New exact-head Tests and Security pass.
- [ ] New exact-head Build and TLC pass.
- The previous failing run is retained as evidence; the corrected suite is not yet verified.



## Approval signing-key history REPLACE guard — 2026-12-01

- Fresh inspection confirmed PR #1 is already merged into `main`; continued on the existing open/draft PR #22 branch `hardening/audit-transition-serialization`.
- Rechecked exact pre-increment head `a77cbfeaef339f34d8a18fb3399d86e1559a07a1`: Tests, Security, Build and Formal Verification all completed successfully. The latest exact-head run results are recorded in the PR conversation and workflow pages; the prior status entry has been superseded.
- Review found that SQLite's `INSERT OR REPLACE` conflict handling can replace an existing `signing_key_events` row without invoking the existing DELETE trigger when `recursive_triggers` is disabled (the default for a plain sqlite3 connection). The existing append-only test covered DELETE only.
- Added `signing_key_events_no_replace`, a BEFORE INSERT trigger that rejects an explicitly reused event_id. It protects the existing event row even when the caller uses a normal SQLite connection with recursive triggers disabled.
- Added a regression that confirms `PRAGMA recursive_triggers=0`, attempts `INSERT OR REPLACE` against an existing event_id, expects the append-only error, and verifies the original event is unchanged.
- Implementation commit: [ac666d0](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/ac666d042ffbce0d9680ae1b7e4fb3a4d111b5fb).
- Regression test commit: [3af0ccd](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/3af0ccd6b3d4be623dc487cb1f54cc036ff56776).
- [ ] Exact-head Ruff and pytest verification.
- [ ] Exact-head compileall and dependency check.
- [ ] Exact-head wheel build and TLC lifecycle verification.
- Limitation: SQLite triggers protect against ordinary SQL writes that respect schema objects; a user with direct database-file control can still drop triggers, rewrite the database or replace the file. This is not tamper-proof independent witness storage.
- Canonical capability definitions 1–84 and meta-rules 1–15 remain unavailable as verifiable original text. The partial excerpts in `docs/SOURCE_RECOVERY.md` are explicitly unauthenticated and were not imported. The interaction matrix remains unpopulated; unknown pairs stay denied or require human review.
- Safety remains unchanged: autonomy L0/L1, execution disabled, trust enrollment and privilege expansion human-gated, ENABLED lifecycle transitions human-gated. PR #22 remains open, draft and unmerged.

Next: continue the audit-integrity review of approval-key event history and its external witness/backup recovery boundary; do not claim append-only history is tamper-proof.



### Exact-head verification — approval signing-key history REPLACE guard (2026-12-01)

Final documentation-head commit: `b9fc500f0c8a22641b5408eda987d0aec6ad433a`.

- [x] Tests workflow — **537 passed in 30.17s**.
- [x] Security workflow — **537 passed in 31.24s**.
- [x] Ruff — `ruff check src tests` reported “All checks passed!” in Security.
- [x] Python compileall — passed in Tests and Security.
- [x] Security dependency check — `pip check` passed.
- [x] Wheel build — passed.
- [x] TLC lifecycle safety model check — passed.
- Exact-head evidence: [Tests — 46570871571](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/46570871571), [Security — 46570871515](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/46570871515), [Build — 46570871516](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/46570871516), [Formal Verification — 46570871495](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/46570871495).
- Documentation-only follow-up head `5aa9826c6785d5e94452e44ba2ceebce67ed36f6` also passed all four workflows: Tests **537 passed in 30.80s**, Security **537 passed in 28.56s**, Ruff/compileall/pip check passed, wheel build passed and TLC passed. Runs: [Tests — 46571049522](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/46571049522), [Security — 46571049446](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/46571049446), [Build — 46571049469](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/46571049469), [Formal — 46571049439](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/46571049439).
- The code change is [ac666d0](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/ac666d042ffbce0d9680ae1b7e4fb3a4d111b5fb); the regression is [3af0ccd](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/3af0ccd6b3d4be623dc487cb1f54cc036ff56776). The final documentation head above includes both.
- Source recovery was rechecked against the repository's `docs/SOURCE_RECOVERY.md`, targeted conversation context and Library search. The partial excerpts for capabilities 1–6 and meta-rule 1 remain explicitly unauthenticated; no canonical definitions were imported. The exact original 1–84 / 1–15 source remains blocked. Interaction-matrix entries remain empty/unknown and fail closed.
- Process note: an intermediate GitHub Contents API update briefly created an empty `src/nexora/approval.py` commit (`add2421`). The file was immediately restored to its pre-update blob in `27d7686` before the actual guard was applied. The final tested tree contains the full module plus the new trigger; the intermediate commit remains visible in branch history and was not used as a verification head.
- No local checkout or local pytest/Ruff/compileall run was performed; the evidence above is from GitHub Actions.
- SQLite schema triggers are not tamper-proof against a database owner who can alter the schema or file. External/off-device witness anchoring and OS/device qualification remain outstanding.

Next: review how approval-key history is anchored into independently controlled witness/backup records, and verify recovery detects out-of-band database replacement or schema tampering. Keep trust enrollment, execution and privilege expansion disabled/human-gated.

## Approval-key history schema tamper detection — 2026-12-02

- Fresh inspection confirmed PR #22 remains open/draft/unmerged on `hardening/audit-transition-serialization`; PR #1 is already merged into main. Exact previous documentation-head workflows completed successfully: Tests and Security **537 passed**, Ruff/compileall/pip check passed, wheel build and TLC passed.
- Review found `CREATE TRIGGER IF NOT EXISTS` silently preserves an existing trigger with the same name even if it has been dropped/recreated with weakened SQL. The store previously did not validate the trigger definitions before continuing.
- Added a preflight check for an existing approval store: the signing-key history table must exist alongside the trusted-key table, and all three append-only guards must match the expected normalized SQL before any schema initialization continues. A missing or altered guard now raises `key_history_schema_integrity_failed` and is not silently repaired.
- The expected guards cover UPDATE, DELETE and event-ID INSERT OR REPLACE. New databases still create the guards and verify them immediately afterward.
- Implementation: [f67f1126](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/f67f1126fe14279fddbb0145a38cfc5b69ad5fbb).
- Added regressions for a dropped guard and a weakened same-name guard: [70445144](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/70445144b5569b5f05a78cf2212a9bc246ad8078).
- [ ] Exact-head Ruff and pytest.
- [ ] Exact-head compileall and dependency check.
- [ ] Exact-head wheel build and TLC lifecycle verification.
- No local checkout or local test execution was available; exact-head GitHub Actions is required before marking this increment verified.
- Limitation: detecting missing/altered trigger definitions protects against schema drift visible at store open, but cannot prove the history was not modified while a guard was absent, nor defend against an attacker able to replace the database, rewrite rows and restore the schema. Independent witness anchoring remains required.
- Original capabilities 1–84, meta-rules 1–15 and the interaction matrix remain unavailable as authenticated canonical source. No definitions were inferred/imported. Autonomy L0/L1; execution disabled; privilege expansion and ENABLED states remain human-gated.

Next: inspect exact-head CI; if green, extend approval-history integrity to an externally verifiable checkpoint/backup binding. Keep PR #22 open, draft and unmerged.


## Legacy approval-store migration compatibility correction — 2026-12-03

- Fresh inspection of the prior exact-head CI found Tests and Security both failed on the same existing migration regression: `test_legacy_trust_rows_receive_expiry_during_migration` (538 passed, 1 failed in each workflow). Ruff passed; the test failure occurred because the new history-schema preflight treated a known pre-history legacy trust table as a tampered modern database.
- Corrected the preflight to allow migration only when the existing `trusted_signing_keys` table has the exact legacy five-column schema (`fingerprint`, `public_key`, `label`, `active`, `enrolled_at`) and no history table. The normal initialization then creates the history table and all guards, and immediately verifies them. Any other database missing the history table still fails closed; existing modern stores still require the full verified history schema.
- Implementation commit: [31c00faf](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/31c00fafc23cb43dd7fc93d6e7819914736828bf).
- [ ] Exact-head Tests and Security pytest.
- [ ] Exact-head Ruff, compileall and pip check.
- [ ] Exact-head wheel build and TLC verification.
- No local checkout or local test run was available. Exact-head GitHub Actions evidence is pending; no passing result is claimed yet.
- Source recovery remains blocked: prior-conversation retrieval did not return canonical verbatim capabilities 1–84, meta-rules 1–15 or the populated interaction matrix. Repository history indicates a separate source-backed catalogue of IDs 85–264 and 30 meta-rules, but that is not a substitute for the missing original material. Unknown matrix pairs remain blocked/escalated.
- Safety remains unchanged: autonomy L0/L1, execution disabled, privilege expansion and ENABLED transitions human-gated. PR #22 remains open/draft/unmerged.

Next: inspect exact-head CI and correct any failures before starting another increment. If green, continue the independent witness/recovery binding review; do not claim SQLite triggers alone provide tamper-proof custody.


## Witness key-inspection path hardening — 2026-12-04

- Replaced the witness-independence inspector's `lstat()` followed by pathname-based `read_bytes()` with checked descriptor opening through the shared `open_regular_file` helper.
- Private-key inspection now enforces a 64 KiB read bound, derives POSIX permissions from `fstat`, reads from the opened descriptor, and compares descriptor identity with the current path after the read.
- File reuse detection now compares descriptor-derived device/inode identities, detecting hard-linked paths that lexical path comparisons alone miss.
- Added regressions for path replacement after open, oversized private-key input and hard-linked key paths.
- Implementation: [1d5b8c7](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/1d5b8c707fea6e613231a1c178ea7136f51f8185); tests: [14ebbdb](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/14ebbdb25ccd208e6ea06c19bddd3e7ed1d766d6).
- [ ] Exact-head Ruff and pytest.
- [ ] Exact-head compileall and dependency check.
- [ ] Exact-head wheel build and TLC lifecycle verification.
- No local checkout or local test execution was available; GitHub Actions must verify this increment.
- This remains a local key-separation diagnostic. It cannot establish off-device custody, separate administrators, hardware-backed keys or remote witness operation.
- Original canonical capability definitions 1–84, meta-rules 1–15 and the interaction matrix remain blocked pending authenticated source. Unknown pairs remain denied/escalated. Autonomy L0/L1; execution disabled; privilege expansion and ENABLED transitions remain human-gated.

Next: inspect exact-head CI; if green, continue the approval-history to independently held witness checkpoint/recovery binding review. Keep PR #22 open, draft and unmerged.


## Witness key in-place mutation detection — 2026-12-05

- The read-only witness-independence inspector now compares descriptor metadata before and after reading private-key bytes: size, modification time, change time, permission bits and link count, in addition to device/inode and path identity.
- This rejects observed same-inode rewrites or metadata changes during inspection; checking only device/inode was insufficient because an attacker can modify file contents without replacing the inode.
- Added a regression that rewrites the same witness-key inode with another valid PEM key after the inspector reads the original bytes and verifies that the metadata change is rejected.
- Implementation: [3e6e37c](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/3e6e37cb705c9024a1ce4709d74e64c0f45e8f2e).
- Regression: [3c8f40e](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/3c8f40ec004229e1e7710aedd9a78f8a0c3eab59).
- [ ] Exact-head Ruff and pytest.
- [ ] Exact-head compileall and pip check.
- [ ] Exact-head wheel build and TLC lifecycle verification.
- Previous head `45f8b70e8756698735a338026aa67865cad75de0` passed Tests, Security, Build and Formal Verification. The new implementation/test head is not yet verified; no passing claim is made for this increment.
- No local Windows checkout or test execution was available. Exact-head GitHub Actions is required.
- This remains a local key-separation diagnostic. It does not prove independent host custody, remote witnessing, hardware-backed keys or independent operator control.
- Original capabilities 1–84, meta-rules 1–15 and the complete interaction matrix remain blocked pending authenticated source. Unknown matrix pairs remain denied/escalated. Autonomy L0/L1; execution disabled; privilege expansion and ENABLED transitions remain human-gated.

Next: verify exact-head CI, then continue approval-history to independently held witness checkpoint/recovery binding. Keep PR #22 open, draft and unmerged.


## Deterministic witness mutation regression correction — 2026-12-06

- Exact-head Tests and Security runs for `06fe7c277f3fa951cd321a6f2bffed4c12c3a8d5` failed: **542 passed, 1 failed** in each pytest job. Ruff, compileall, pip check, Build and TLC passed.
- The sole failure was the new same-inode mutation regression: a fast CI filesystem did not guarantee a distinguishable timestamp when the file was rewritten with same-length bytes. The production metadata-stability check was not shown to fail; the test's timestamp assumption was nondeterministic.
- Corrected the regression to explicitly advance the same inode's `mtime_ns` by one second after rewriting, ensuring the test exercises metadata-change detection deterministically. No production policy or behavior was changed.
- Test correction commit: [0ba5c0d](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/0ba5c0d3b797c3ce85d429319aa63cc2f0f73a18).
- [ ] Re-run exact-head Tests and Security pytest, Ruff, compileall and pip check.
- [ ] Re-run exact-head wheel build and TLC.
- Prior exact code head `3e6e37cb705c9024a1ce4709d74e64c0f45e8f2e` passed all four workflows, but the added regression at `3c8f40ec004229e1e7710aedd9a78f8a0c3eab59` exposed the nondeterministic assertion. The corrected test is not yet verified.
- Continue with no unrelated feature work until this CI correction is green. Keep PR #22 draft/open/unmerged; execution disabled and autonomy L0/L1.


## Witness mutation regression targeting correction — 2026-12-07

- Re-inspected exact-head CI for the deterministic regression correction. Tests and Security still failed: 542 passed, 1 failed. The failure was not a timestamp-resolution issue: the test's monkeypatched os.fdopen mutated the witness file during the earlier backup-key read, before the witness inspector captured its initial metadata. The test therefore did not exercise the intended race.
- Corrected the test hook to compare the opened descriptor's device/inode with the witness file and mutate only when the witness descriptor itself is being read. Other key reads now use the original fdopen unchanged.
- This is a regression-test targeting correction only; production code and safety policy are unchanged. Exact-head Ruff/pytest/compileall/pip check/build/TLC must be rerun before this increment is considered verified.
- Correction commit: 2c6c3aa8c05f52c2e6e3075e40fa3be45efc57af
- Blockers remain: authenticated canonical capabilities 1–84, meta-rules 1–15 and complete interaction matrix; external witness custody and cross-platform/device qualification.
- Next: inspect exact-head CI. If green, continue independently held witness checkpoint/recovery verification. Keep PR #22 draft/open/unmerged; autonomy L0/L1 and execution disabled.


## Lifecycle checkpoint race detection — 2026-12-08

- Fresh repository/PR inspection confirmed PR #1 is already merged into `main`; continued on open/draft/unmerged PR #22, branch `hardening/audit-transition-serialization`. Open PRs at inspection: #22, #21, #20 and #19; no standalone open issues were returned.
- Rechecked the previous exact branch head `dbb6c846ad2d4d93c12a5fbd5157d99ac95f902b`: Tests, Security, Build and Formal Verification all completed successfully. Tests and Security passed; Build and TLC passed.
- Safety review found `verify_lifecycle_chain_anchor` verified the local lifecycle head, then checked the external witness log, but did not re-read the registry. A lifecycle event committed during witness verification could make the function report the old checkpoint as `ANCHORED` even though the database had advanced.
- Added a second read-only chain verification after witness verification. The anchor is accepted only if the current chain remains valid and its head still equals the initially checked head. The result reports `current_chain` and `chain_changed_during_verification`; any observed advance fails closed as `ANCHOR_MISMATCH`.
- Implementation: [362f064f](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/362f064ff03418523b7fecb364cf2ab2ab191a0c).
- Added a regression that advances the registry during witness verification and asserts the stale checkpoint is rejected: [617d6aa5](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/617d6aa5f21ae9f951746f11b17f296d9067ae38).
- [ ] Exact final-head Ruff and pytest.
- [ ] Exact final-head compileall and dependency check.
- [ ] Exact final-head wheel build and TLC lifecycle verification.
- CI started on code head `362f064f` (Tests, Security, Build and Formal Verification were in progress when inspected). No workflow run was yet returned for final test head `617d6aa5`; the increment is not verified.
- No local checkout or Windows/device execution was available. GitHub Actions exact final-head evidence is required.
- Limit: the second read catches an observed registry advance before/during witness verification; this is a point-in-time check, not a lock against privileged filesystem replacement or writes after the final read. The local chain is not an independent trust anchor.
- Original canonical capability definitions 1–84, meta-rules 1–15 and complete interaction matrix remain blocked pending authenticated source. No definitions or unknown matrix relationships were invented. Unknown pairs remain blocked/escalated.
- Safety unchanged: autonomy L0/L1; execution disabled; privilege expansion and ENABLED transitions require human approval. PR #22 remains open, draft and unmerged.

Next: inspect exact final-head CI and fix any failures before unrelated work. If green, continue recovery verification for database replacement and stale independently held checkpoints; physical off-device/off-administrator witness custody remains an operator qualification, not a code-only claim.


### Signed backup publication directory durability — 2026-12-09

- Added POSIX directory fsync after both signed backup and manifest final names are published. Files are already flushed/fsynced; this additionally persists the containing directory entries before `create_backup` reports success.
- Directory-sync failure is fail-closed: the existing identity-bound cleanup removes only the backup/manifest leaves that still match the retained descriptors.
- Windows has no portable directory-fsync contract in Python's standard library; this helper is a no-op there and Windows durability qualification remains explicitly outstanding.
- Added two regressions: successful publication calls the directory sync before returning, and injected directory-sync failure removes the just-published pair without leaving a partial backup.
- Code: [a311f4a2](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/a311f4a238c677ac1da32dc80974310ac8abdfbd); tests: [6bca9d56](https://github.com/abdulraheemnohri/NEXORA-SENTINEL/commit/6bca9d560e9c0e62dc77cdc0ec32958dff949b33).
- Exact-head Ruff, pytest, compileall, pip check, wheel build and TLC are pending; do not claim this increment verified until CI finishes on the final documentation head.
- No local checkout/Windows/Android device verification was available. This does not qualify external witness custody, parent-directory tampering resistance, or power-loss behavior on particular filesystems.
- Canonical capability definitions 1–84, meta-rules 1–15 and the complete interaction matrix remain source-blocked; no missing material was inferred. Autonomy remains L0/L1, execution disabled, privilege expansion human-gated; PR #22 remains open/draft/unmerged.

Next: exact-head CI; then operator-controlled off-device/off-administrator witness transfer and restore qualification when independently controlled environments are available.


## Signed backup publication durability verification — 2026-12-10

- Re-inspected the repository, open PRs, issue search, PR #22 description, current backup implementation/tests, and exact-head workflow runs before continuing.
- PR #1 is already merged into main; active safety work remains on `hardening/audit-transition-serialization` in draft PR #22. Other open PRs at inspection: #24 (Dependabot cryptography), #23 (Dependabot actions/download-artifact), #21 (provider registry), #20 (loopback diagnostics), and #19 (source validator). No standalone open issue was returned by the repository-scoped open-issue search.
- The previous backup durability head `257b60d6e6e5de9dbb325ee563bfe6906431847d` has four completed successful pull-request workflows: Tests (run 48222089743), Security (48222089708), Build (48222089638), and Formal Verification (48222089742). These exact-head workflow results are the available CI evidence; no local Windows/Android execution is claimed.
- The POSIX backup publication directory-fsync change and its two regression tests are therefore CI-verified on that SHA. This does not qualify Windows directory durability or filesystem power-loss behavior beyond the tested CI environment.
- No production code change was needed in this run; the outstanding work is environmental/source qualification rather than another speculative filesystem change.
- Blockers remain: authenticated canonical capabilities 1–84 and meta-rules 1–15 are incomplete; the complete interaction matrix remains unknown and unknown pairs stay blocked/escalated; independent off-device/off-administrator witness custody, Windows/macOS and Android device qualification, and OS-enforced sandboxing remain unverified.
- Safety remains unchanged: autonomy L0/L1, execution disabled, and privilege expansion/ENABLED lifecycle transitions human-gated. PR #22 remains draft, open and unmerged. No release was published.

Next: continue independent witness checkpoint/recovery binding review and qualify transfer/restore only when independently controlled storage, key custody and administrative control can be evidenced. Do not infer canonical definitions or interaction relationships.


## Documentation-head CI verification — 2026-12-11

- Re-inspected the open PR #22, branch comparison, recent repository commits, open-issue search, project status and the PR's latest recorded implementation history.
- Confirmed the PR #22 documentation/status commit `bbce5940af66ce247f14487e49b1ae134e3fd8e4` has four completed successful pull-request workflows:
  - Tests: https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/48461782664
  - Security: https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/48461782652
  - Build: https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/48461782660
  - Formal Verification: https://github.com/abdulraheemnohri/NEXORA-SENTINEL/actions/runs/48461782695
- All four returned `status=completed` and `conclusion=success`. This confirms the documentation/status head and the code already recorded in the preceding 2026-12-10 entry. It does not constitute Windows/macOS/Android device qualification or independent witness-custody evidence.
- No production code was changed in this run. The connector's recent-commit search did not expose a newer branch-head SHA; the branch comparison confirms the active branch is 87 commits ahead of its stacked base. The verified SHA above is the latest explicit status commit recorded in the PR and project log, not an independently retrieved Git ref SHA.
- Remaining blockers: authenticated canonical capability definitions 1–84 and meta-rules 1–15; complete interaction matrix; independently controlled witness custody; platform/device qualification; OS-enforced sandbox and release qualification. Unknown interaction pairs remain blocked/escalated. Autonomy L0/L1; execution disabled; privilege expansion and ENABLED lifecycle transitions remain human-gated.

Next: obtain the exact current branch-head SHA through a direct Git ref read, then inspect its workflow results before another code increment. Continue only after confirming no newer failing CI exists. Keep PR #22 draft/open/unmerged; no release or capability activation.
