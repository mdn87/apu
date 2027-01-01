# Changelog

## Unreleased

- Support report-only `apu unblock --in-session` in Codex Cloud when the
  current thread has no local transcript. Keep guidance local and preserve
  the normal session checks for recorded conversations.

- Add `apu unblock` for session-bound recovery, checked Autowork feedback,
  a gate override register and a grouped capability backlog. Show delivery
  status separately from the reported outcome of the original task.

- Detect user-verification handoffs in Codex and Claude sessions and operator
  reports. Distinguish affirmative physical/access/subjective barriers from
  routine testing topics.
- Version `wtf` and `ezpz` recovery guidance to require agent-owned validation
  across CLI, API, data, artifact and UI tasks, without making human acceptance
  a default gate. Preserve legacy prompt hashes and existing authorization.

## 0.12.0 — 2026-11-20

- Add an opt-in nightly review of completed Dias turns in Claude Code and Codex.
  APU keeps source verification and usefulness labels on the workstation and
  publishes a bounded summary for Taskmaster's morning report.

## 0.11.0 — 2026-10-25

- Add an opt-in Claude native continuation panel after exact-session diagnosis
  and preparation. Its button reserves and revalidates a durable attempt before
  native delivery; it never launches a second provider process.
- Persist duplicate prevention and separate queued/started/turn-ended/unknown
  delivery observations from operator-attested recovery. Hide the action in
  subagent, busy, stale and already-submitted views.
- Bind native attempts to diagnosed evidence while retaining the full transcript
  hash. Recognized APU local command bookkeeping does not invalidate its own
  diagnosis or create a fresh replay identity.
- Qualify a controlled Windows Claude Code 2.1.296 native turn. Live Desktop,
  other operating systems, concurrent session switching and actual recovery
  effectiveness remain unqualified; see the native continuation evidence.

## 0.10.0 — 2026-10-25

- Add `apu packages upgrade`, `status`, and `rollback`. Claude plugin updates
  are journaled, verified against the exact expected version and tree, and
  restored through APU snapshots on failure or mismatch.
- Add previewed, resumable evidence retention: `apu behavior prune` writes a
  preview and applies only a saved, unchanged plan.
- Run the Claude dispatch runner inside verified workspace isolation
  (`apu dispatch --runner claude`).
- Discover Claude session history directly during audits.
- Add evidence schema v3, now the default. It keeps v2's selector provenance,
  interprets typed Codex command-result envelopes (explicit nonzero, zero,
  running and unknown statuses), and classifies `exec_command` requests by their
  `cmd` argument. V1, v2 and v3 records stay in separate append-only routes, and
  failed, running or unknown results can no longer count as passing tests.
- Classify Codex execution commands safely when normalizing evidence, and
  preserve structured Codex results with versioned replay.
- Install the Dias board note-path exemption into the live Claude start-of-turn
  gate hook through an APU receipt; the gate stays off.
- Add `apu retire --receipt PATH --reason TEXT` to acknowledge a stale
  installation record. It refuses when no other active installation covers the
  targets or when the record still validates (override with `--allow-uncovered`
  and `--force`), leaves the receipt, backup and outcomes untouched, and shows
  the entry as a passing `retired` row in `apu status` and `apu validate`.
  Monitoring display stops at the retirement time.
- Report an earlier installation as superseded when a later active installation
  started from exactly the hash the earlier one installed, so a second install
  of the same file no longer turns `apu status` red.
- Check at install time that a new installation continues the recorded chain.
  When a file was changed outside APU since the latest active installation
  wrote it, `apu apply` now stops before any write and names the file, the
  earlier installation and both hashes. `--acknowledge-drift REASON` proceeds
  and records the acknowledgment on the new receipt; the older installation's
  mismatch on that file then validates as superseded for as long as the new
  installation is active. Adopted-unchanged files and retired installations do
  not trigger the check.
- Make `apu rollback` keep the registry entry's earlier fields (`applied_at`,
  `monitoring_started_at`) instead of replacing the entry, and refuse a retired
  installation unless `--allow-retired` is given.
- Stop reporting drift for a file that APU adopted unchanged. `apu status` no
  longer fails when such a file, for example `~/.codex/AGENTS.md`, is edited
  later; files APU wrote still fail on drift.

## 0.9.0 — 2026-10-18

- Add the optional `apu-session` Claude Code plugin (0.1.0) with
  `/apu-diagnose` and `/apu-prepare`. Both call the existing CLI for the exact
  current session (`apu-wtf --fresh`, `apu-intervene --dry-run`); neither
  submits a prompt, resumes an agent, enables a watcher or changes policy.

- Expand `apu ezpz` to recover unresolved outcomes, ineffective retries, and
  unnecessary approval requests. Recovery diagnoses distinguish the operator's
  report from a verified cause; the report is included in the hashed continuation.
  Add `--prompt` and show the recovery instruction in normal output. Preserve
  existing easy-decision diagnoses and all session and barrier checks.
- Stop treating a completed model turn as a completed user task. Intervention
  records expose turn completion separately and keep the outcome unverified
  until the operator records a result. Reject insufficient-evidence interventions
  and instructions that changed after diagnosis.

- Add `apu wtf` and `apu ezpz` alongside the existing hyphenated commands,
  with shared help, plain-language results, session/evidence context, and
  actionable attribution errors. Continuation commands name the exact
  diagnosis; insufficient evidence asks for context instead of continuation.
- Scope default `wtf` incident reuse to the current directory. Add `--fresh`
  to inspect the run again, retain explicit `--incident` access from other
  directories, and reject conflicting incident/session selectors.

- Add an end-to-end I3 session driver that plays a gated operator session
  against the live hook and checks the detector's reading, and a part-b gate
  script that widens the note exemption to `.dias/` (rendered plan; operator
  applies).
- Add `apu behavior gate-cost` and a gate-log join in `apu behavior audit`:
  read the gate hook's decision log, join decisions to turns and tool names,
  and compute I3 (completed read-only turns while a plan was pending, per
  objective). Prompt excerpts are dropped at parse time. An audited session
  over the target gets a `read-only-turns-while-pending` finding.
- Resolve the start-of-turn gate rule gaps with a new dated intervention
  script anchored on the live hook (the 2026-09-09 render-from-backup plan
  would have discarded later operator changes): steer list without imperative
  verbs, halt words narrowed to leading or imperative use, a leading halt
  outranking the question check, the content-free gate decision log, and the
  I4 note-write exemption. Installed through `apu apply` with a receipt and
  proven on the live hook by a new proof driver (31 rows, 0 mismatches).
- Add `apu-ezpz`: mark and diagnose, in one step, a stop where the agent
  should have made a simple reversible decision itself. The incident carries
  the operator-asserted `easy-decision-gate` signal; the diagnosis and
  `apu-intervene` use the new `primary-agent-easy-decision-resume-v1`
  template (choose the default, state it, continue). Diagnoses now name the
  template the intervention will use instead of hard-coding one, and barrier
  evidence still refuses automatic intervention.
- Make the mutating `apu apply` session gate provider-neutral: `--provider
  claude-code` binds the apply to a fresh Claude Code session in the exact
  working directory; automatic selection still fails closed on ambiguity.
- The gate intervention script gains `--plan OUT_DIR`, rendering the patched
  hook and an approved APU plan (merge, full file, precondition hash) so the
  change installs through `apu apply` with a receipt and rolls back through
  `apu rollback`.
- Fix `apu-wtf` so explicit `--provider`, `--session-id`, `--cwd`, and
  `--trace-root` selectors are honored when a latest incident already exists:
  the latest incident is reused only when it matches every selector, otherwise
  a fresh incident is marked instead of failing with a provider mismatch
  against a stale incident from another provider or project. Text output now
  names the diagnosed incident and provider.
- Add `docs/cases/` with the first intervention case: the start-of-turn
  approval gate, its before state, and the definition of improvement.
- Add provider-neutral live incident attribution for Codex and Claude Code,
  including strict cross-provider ambiguity handling and `--provider` CLI
  overrides.
- Normalize bounded Claude Code transcript snapshots into content-minimized
  evidence, bind provider/session/cwd before resume, and emit fail-closed
  `claude --resume` continuations.
- Detect request substitution and treat configured permission or hook denials
  as operator-designed barriers rather than invented gates.
- Report content-free selector health per provider while retaining the 0.9
  aggregate status fields.
- Add typed, fail-closed Codex session attribution with exact cwd matching,
  bounded freshness, unique-active automatic selection, and bounded
  `no_attribution` reason codes.
- Revalidate the exact session/cwd binding before intervention and before the
  mutating `apu apply` command; enforce `durable_policy_mutation: false` in code.
- Add content-free selector health with attribution time, ambiguity count,
  heartbeat, package version, and build revision.
- Add strict evidence schema v2 selector provenance, a dual-version reader,
  version-separated storage routes, and an explicit complete-v1 writer for
  staged rollout or rollback.
- Add strict, content-addressed contracts for importing redacted Autowork
  behavior evaluation receipts and proposing review-only Lugos Orca behavior
  registry patches.
- Require exact registry revisions, canonical hashes, privacy rejection,
  `requires_review: true`, and `apply_authorized: false`; APU neither launches
  providers nor applies these proposals.

## 0.8.0 — 2026-08-14

- Add bounded behavioral audits over recent or operator-marked Codex and
  Claude Code session evidence.
- Default audits to the current project, seven days, twenty sessions, and 256
  MiB of source records, with no unbounded all-history mode.
- Detect repeated failures and denials, incomplete request/result pairs,
  post-completion activity, stale repository observations, dirty completion,
  and completion after a later mutation invalidated the last successful test.
- Verify replayable transcript evidence, preserve hook evidence as observed,
  suppress incident findings when a legitimate barrier is recorded, and bind
  findings to incident-time and current-at-audit instruction surfaces.
- Persist only safe metadata, hashes, evidence references, and detector codes;
  provider messages, reasoning, commands, tool bodies, and environment content
  remain outside APU state.

## 0.7.0 — 2026-08-14

- Add a provider-neutral, content-minimized execution evidence plane.
- Normalize Codex JSONL and lifecycle-hook inputs into invocation, result, and
  repository-state observations without retaining message, command, or result
  bodies.
- Bind Codex evidence to replay-verifiable transcript prefixes and correlate
  tool requests with results through hashed identifiers.
- Add `apu evidence` ingestion, state observation, reconciliation, and source
  verification commands.
- Attach normalized evidence references to autonomy-loss incidents and detect
  repeated identical tool failures and repeated permission denials.

## 0.6.0 — 2026-08-12

- Add the `primary-agent-autonomy-loss` Codex JSONL watcher.
- Add `apu-event`, `apu-wtf`, `apu-intervene`, and `apu-watch` console commands.
- Persist content-free incident evidence, ranked pressure-source diagnoses, and
  ephemeral intervention results without changing durable policy.

## 0.5.0 — 2026-08-07

First tagged beta release.

- Deterministic repository and machine-level instruction auditing.
- Reviewable plans, transactional apply, validation, receipts, and rollback.
- Fidelity-preserving snapshots with journaled restore and resume.
- Immutable campaigns and privacy-preserving work-order generation.
- Guidance baselines, model registry provenance, and package research.
- Capability-tested isolated Codex dispatch with staged secret handling.
- Activation-keyed efficacy policy with promotion proposals and demotion
  overrides.

Automated Claude dispatch and provider-managed package upgrades remain
fail-closed until their isolation and exact-rollback contracts can be proven.
