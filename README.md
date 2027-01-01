# APU — Agent Policy Updater

APU is a local-first command-line tool for auditing, simplifying, installing,
and evaluating durable coding-agent instructions.

The deterministic core inventories Codex and Claude instruction surfaces,
produces reviewable JSON plans, applies approved changes transactionally, and
rolls them back from local receipts. Optional behavioral fixtures can run
through an independently installed and authenticated Codex or Claude CLI.

## Install and use

### Optional Claude session commands

After installing APU's CLI from this checkout (native continuation requires
0.11.0 or later), load this checkout with
`claude --plugin-dir /absolute/path/to/apu`. On Claude Code 2.1.287+,
`/apu-diagnose` passes the current provider, session ID and working directory
to `apu-wtf --fresh`. It saves an ordinary APU incident and diagnosis and prints
their IDs and the existing status. It does not infer a session from nearby
files or replace journal evidence with mod events.

`/apu-prepare` uses that saved diagnosis with `apu-intervene --dry-run`.
APU owns attribution, barrier checks, prompt integrity and policy-mutation
checks. A refusal stays a refusal. A successful preparation prints the saved
continuation argument vector and leaves its outcome unverified. Repeating the
command returns the same preparation in the current mod instance. Neither
diagnosis nor preparation submits a prompt, enables a watcher or changes policy.

`/apu-continue` opens a native panel. Its **Continue this session** button
revalidates the diagnosis, provider, exact session and directory, current
evidence, saved prompt and prohibition on durable policy mutation. It durably
reserves the attempt before calling Claude's native submit API. It never runs
the printed `claude --resume` command alongside the live session. Stay in the
same idle main session until delivery settles; do not clear, resume, switch
directories or reload while submitting. The API has no atomic expected-session
argument, so that concurrent lifecycle case is not qualified.

The panel records queued/started/turn-ended observations against the same APU
incident. A turn ending is not proof of recovery: `outcome_verification` stays
`unverified` until the operator records an ordinary intervention result.
A repeated claim of the same evidence cannot return a prompt, including after
reload or a lost response. No automatic resend occurs. Unknown delivery needs
artifact inspection before any new diagnosis or manual recovery.

APU keeps the full transcript hash for audit. A second evidence hash excludes
only the recognized inert `/apu-diagnose`, `/apu-prepare`, and `/apu-continue`
local command records emitted by Claude Code 2.1.296. New user/model/tool
content, policy records, malformed rows and unknown records invalidate the
diagnosis. An older incident without that hash must be captured again.

Clear, resume, branch, reload and directory changes discard the adapter's
cached diagnosis. Diagnose the current session again before preparing. Failed
or timed-out calls are not retried automatically; inspect APU's saved artifacts.
Diagnosis and preparation are explicit immediate commands with a 15-second
subprocess deadline. Continuation opens a panel and requires a separate button
press: the native host forbids submission from a command handler. There is no
background polling. The ordinary CLI remains available without the mod for
both Codex and Claude. `apu-watch` controls the watcher and is separate from
these commands.

The pilot targets native Windows first. Run `claude plugin validate .` and
`claude plugin test .`; the generated types and runtime were checked with
Claude Code 2.1.296. Windows CLI native delivery and exact turn correlation
passed a controlled live fixture; [qualification evidence](docs/incidents/2026-10-25-native-continuation.md)
distinguishes that from real recovery. macOS/Linux, live Desktop, operator-effort
measurement, concurrent lifecycle changes and voice transport remain separate
qualification work. No UI event implies successful recovery.

### Portable CLI

```console
python -m pip install .
apu audit /path/to/repository --json inventory.json
apu propose --inventory inventory.json --output plan.json
apu review plan.json
apu apply plan.json
apu validate
```

`apu init /path/to/repository` creates a draft preview. Add `--apply` for the
explicit interactive review and transactional installation flow.

## System audit and restore points

M5 adds deterministic machine-level inventory and campaign-grade restore
points. Declare the roots APU may inspect in
`~/.config/apu/profile.toml` (or `%APPDATA%\apu\profile.toml` on Windows):

```toml
schema_version = 1
global_surfaces = ["~/.claude", "~/.codex", "~/.agents"]

[[roots]]
path = "~/Desktop/MyDocs"
excludes = ["node_modules", "archive/**"]
```

Root exclusions are enforced before APU descends into matching directories or
reads matching instruction surfaces. They constrain both nested repository
discovery and each selected repository's child inventory.

```console
apu system audit --json system-inventory.json
apu snapshot create --label before-policy-update
apu snapshot list
apu snapshot diff SNAPSHOT_ID
apu snapshot restore SNAPSHOT_ID
apu system status
```

Snapshot manifests preserve object types, links, junctions, empty directories,
content hashes, and meaningful POSIX modes. Restore is journaled and reverses
completed swaps on failure; interrupted recovery uses
`apu snapshot restore --resume JOURNAL_ID [--unwind]`.

## Campaigns and work orders

M6 turns a system inventory into an immutable campaign with deterministic
operations and privacy-safe work orders:

```console
apu system propose --inventory system-inventory.json --output campaign.json
apu system apply campaign.json --auto-only
apu system status
```

To explicitly ask APU to consolidate the effective `AGENTS.md` and `CLAUDE.md`
policy for one audited repository, add the repository path:

```console
apu system propose --inventory system-inventory.json \
  --consolidate-instructions /path/to/repository \
  --output instruction-campaign.json
```

This task is explicit rather than an automatic semantic heuristic. It creates
review-required, target-scoped work orders even when the deterministic audit has
no findings. It combines audited machine-level instructions with only the
repository surfaces present in an effective provider stack, excluding inactive
nested files. Effective ancestor instructions are eligible for this explicit
review task; ordinary deterministic operations remain profile-bound. Each work
order includes the stack as untrusted context and asks the runner to state shared
behavior once, keep project facts near the project, preserve provider-specific
syntax, and prefer supported imports when appropriate. APU does not edit live
files during proposal or dispatch; every accepted candidate still requires
review and apply.

Add `--emit-prompts DIR` to export hand-run work orders; APU warns that these
copies are outside private state protection. Credential-exposure findings are
always manual-only and render file, line, and content hash without the value.
Other findings on sensitive surfaces use private sanitized staging and
structurally verified placeholders. Before the first deterministic mutation,
APU locks the campaign, records a campaign-bound snapshot covering every
planned target, and stamps the receipt with campaign, snapshot, and idempotency
data.

## Guidance and model refresh

M7 makes guidance and model identity explicit, versioned inputs. Refresh is
explicit network activity:

```console
apu refresh guidance --profile profile.toml --output guidance-refresh.json
python scripts/refresh_models_with_glas.py --profile profile.toml --output model-refresh.json
apu system audit --profile profile.toml --json system-inventory.json
```

Guidance refresh stores bounded exact-byte HTTPS snapshots privately and emits
a distillation work order. It never adopts model-written guidance
automatically. After reviewing a returned candidate and approval artifact:

```console
apu refresh guidance --profile profile.toml \
  --adopt baseline-candidate.json --approval approval.json
apu guidance diff BEFORE_BASELINE AFTER_BASELINE
```

Model refresh observes installed CLI versions and configured selectors
offline, then resolves them only against fixed official provider listing
endpoints. For an authenticated refresh, create an ignored
`config/glas.models.local.json` manifest mapping BWS provider secrets to
`OPENAI_API_KEY` and `ANTHROPIC_API_KEY`. Set `GLAS_PYTHON` to a Python installation with GLAS and
its Bitwarden dependencies; set `GLAS_ROOT` if GLAS is run from a source
checkout, and `GLAS_HOME` to the selected native-store profile's inventory.
The wrapper removes inherited provider keys before the GLAS launch. An
offline-only operation does not need GLAS. Exact published model IDs can resolve
directly; aliases and omitted defaults remain visibly unverified unless the
authoritative listing supplies their mapping. Failed refreshes preserve the
matching last-known identity as stale rather than presenting it as current.

System inventories now carry a typed baseline/model evaluation context. New
campaigns verify its immutable private artifacts and freeze it in the campaign
manifest; older M6 campaigns remain readable, while v1 inventories must be
regenerated before creating a new campaign.

## Review-only AETA policy intake

APU accepts a content-addressed policy-delta proposal produced from a pinned
Git source by AETA. Intake validates the complete proposal, its content-derived
identity, and its declared source-hash binding; rejects credential-shaped
material; and stores one immutable candidate plus a `pending_review` receipt in
private APU state:

```console
apu intake policy-delta proposal.json
```

This command does not apply, adopt, or promote the proposal. A later APU-owned
review and approval flow must make any policy change.

## Package research

M8 observes tracked Claude packages from authoritative installed metadata,
resolves stable upstream tags during an explicit networked research command,
and stores candidate trees privately by content hash. Add package coordinates
to the system profile:

```toml
packages = ["superpowers@claude-plugins-official"]
```

Then compare one installed package with its latest stable candidate:

```console
apu research packages superpowers --profile profile.toml
apu research packages superpowers --profile profile.toml --upgrade-capability
```

Installed and candidate trees run through the same frozen classifier policy.
Reports contain only relative finding metadata, hashes, provenance, and
explicitly unclassified dynamic surfaces—never instruction bodies. Package
caches and provider-managed installation metadata remain read-only. Archive
links are never created or followed on disk: a versioned manifest records
validated package-internal links, and analysis reads the bound target blob
through that virtual view. Research emits `hold` or `work-order`; applying a
package update is a separate, explicit operation with a verified restore point.

The `apu.package_transactions` library coordinates trusted provider adapters:
it journals before update, verifies the exact version and tree, restores and
verifies the pre-state on failure, and returns a durable receipt. Retries never
repeat an interrupted update. Ambiguous state and failed rollback require
explicit recovery bound to a fresh observation. Per-package locks serialize
APU transactions; adapters must also protect against concurrent provider changes.
Claude updates use the official CLI and APU's existing snapshot/restore journal.
The rule permits APU-managed restoration of Claude files; it does not require an
official provider downgrade command. Before updating, APU captures the plugin
store (cache, installation records, and marketplaces), user settings, relevant
project/local settings, and the selected marketplace checkout if stored outside
the plugin store. Restore points remain protected from snapshot retention.

```bash
apu packages upgrade sample@marketplace --target-version 2.0.0 --target-tree ./reviewed-plugin --operation-id sample-update
apu packages status TRANSACTION_ID
apu packages rollback TRANSACTION_ID
```

`--target-tree` names the reviewed plugin directory, including its manifest.
Alternatively, `--target-sha256` accepts the installed-tree digest, not a research
candidate artifact digest. Claude selects its latest version; APU keeps it only
if both the installed version and tree match the requested target. A failed or
different update triggers restoration and verification of the captured state.
Use `--claude-home HOME` for an isolated home containing `.claude`.

Keep Claude and other writers idle during update and restore. The plugin store
is restored as a unit, so later changes to any captured surface stop automatic
restoration. After inspecting those changes, explicit recovery can bind to the
`current_state_sha256` from `packages status` using
`packages rollback TRANSACTION_ID --expected-state DIGEST`. This authorizes
replacing that observed state with the backup, including later edits. Interrupted
restore journals can resume; unknown state after a crash requires reconciliation.
Linked paths, ambiguous installations, and managed installations are refused.
Restoration covers captured files, not external effects of plugin commands or
Windows ACLs. Restart Claude to load restored plugins; configured automatic
updates can subsequently install a newer version again.

## Isolated dispatch and efficacy

Dispatch accepts only a work order inside APU's private campaign state. On
Windows, the Codex adapter first proves that its confined context can write the
disposable stage but cannot open the live target for writing. If that probe
fails, dispatch is unavailable and the work order stays in the hand-run queue.
Claude dispatch uses the installed Codex CLI as an OS sandbox broker and the
installed Claude CLI as the model provider. It requires a fresh successful
write-denial probe for the exact stage before each invocation. Both CLIs are
required; Windows npm wrappers must expose the native Claude executable.
A per-invocation profile inherits workspace protection and permits only
`api.anthropic.com` through the network proxy, with managed requirements applied.
The Claude process receives staged content through stdin with tools, hooks,
customizations, MCP servers, and session persistence disabled. Only successful
structured edits bound to the staged logical paths are accepted. Authentication
and network access remain subject to the installed provider and sandbox policy;
failures leave the work order unapplied. Timeouts terminate the launched process
tree. APU does not change global profiles or bypass managed requirements.

Select it with `apu dispatch WORK_ORDER --runner claude`. The adapter follows
Claude's [programmatic CLI contract](https://code.claude.com/docs/en/headless);
it does not install a provider or modify live-file permissions.

```console
apu dispatch %LOCALAPPDATA%\apu\campaigns\CAMPAIGN_ID\work-orders\WORK_ORDER_ID.md
apu review %LOCALAPPDATA%\apu\campaigns\CAMPAIGN_ID\plans\PLAN_ID.json \
  --output reviewed-plan.json
apu apply reviewed-plan.json --yes
```

The runner sees only an exact staged copy, or a sanitized copy with structural
placeholders on sensitive surfaces. Returned content is secret-scanned and
quarantined on any file-set, placeholder, relocation, or secret violation.
Accepted output becomes a pending full-file plan; it cannot mutate live files
until reviewed and applied. The resulting receipt remains bound to the
campaign snapshot.

Campaign-bound outcomes derive installed categories from the immutable
campaign rather than trusting user input. `--activate` records an explicit
user attestation; empty activation evidence remains the default.

```console
apu outcome record --receipt RECEIPT.json --task-id TASK_ID \
  --activate guidance-conflict --validation passed
apu outcome promotion --receipt RECEIPT.json --category guidance-conflict \
  --profile profile.toml --deterministic-remediation
apu system status --profile profile.toml
```

Promotion only emits a review-required profile-edit proposal after ten
distinct material activations, a closed monitoring window, no implicating
defects, and green close-window fixtures. One implicating escaped defect writes
a visible APU-private demotion override without editing the profile.

## Resume a stalled task

Run `apu unblock` from the task's working directory. State what the agent
stopped for and the outcome you still need. Keep private data out of the report.

```console
apu unblock "The agent asked me to run the export tests" --objective "Repair CSV export"
apu unblock "Need a technical opinion on retry behavior" --feedback answer
apu unblock "Check the implementation against the plan" --subject plan.md --target src/export.py
apu unblock "Review the design" --subject spec.md --feedback spec --dry-run
```

The command uses the active Codex thread ID when present. Otherwise it requires
one fresh, active session in this directory. For an idle session or ambiguity,
pass `--provider codex` or `--provider claude-code` and `--session-id ID`.
Existing freshness and directory checks apply. With a transcript, the preview
records an incident and diagnosis without reserving delivery or calling Autowork.

APU evaluates the report and recent assistant signals. Treat the verdict as
guidance. A physical observation, explicit stop, required authority or other
detected barrier holds delivery. Continue independent work where authorized.
Use the existing UTP decision and grant process when a person must decide.
An override records a decision to proceed under existing authority. It grants
no permission, satisfies no mandatory review and never changes policy.

### Codex Cloud without a local transcript

Run this in the current thread's working directory. Include the original
objective and any real constraints in the report.

```console
apu unblock "The agent stopped before checking the export" --objective "Repair CSV export" --in-session --feedback none
```

APU tries the normal transcript selector first. If the Codex sessions directory
is empty or absent, `--in-session` can return **report-only** guidance. This
requires a nonempty `CODEX_ENVIRONMENT_ID`, the same UUID in `CODEX_THREAD_ID`
and `CODEX_SESSION_ID`, and the process's current working directory. Any supplied
session ID must match. Stale, conflicting or unreadable local evidence still
blocks this path.

The environment identifies the caller for local advice only. APU cannot
independently verify the conversation. Check the original instructions and
permissions before acting. Reported barriers still hold. This mode never
creates a transcript, issues an override, runs Autowork or sends a message.
Explicit feedback or file reviews require a transcript. When automatic routing
detects a need for advice, the case records the missing feedback in the backlog.

The preview creates no case. A live call saves one private case per environment,
thread, directory, objective and report. Repeating it references that case.
`in-session` means the caller received guidance. The task outcome starts as
`unverified`. Use `--show` and `--record` in the same environment while its state
is available.

### What continues

* The calling agent receives the next instruction in place when an active
  thread matches `CODEX_THREAD_ID` or `CLAUDE_CODE_SESSION_ID`. Follow it
  in the same turn. Use `--in-session --session-id ID` to prevent any external
  delivery. An unconfirmed caller receives a manual continuation.
* An idle Codex exec session runs `codex exec resume`. APU checks for a turn
  completion event. It preserves read-only or workspace-write access and limits
  unrestricted sessions to workspace writes. Unknown modes require a manual
  continuation. An active exec session never gets a second process.
* For an idle Codex Desktop thread, APU uses the local daemon's `queue --thread ID --resume`
  and checks the acknowledgment against that UUID. A warning means resume
  may have failed even though the message was queued. Only sessions recorded
  as Codex Desktop with source `vscode` qualify for this route.
* Without a safe delivery path, including a separate Claude Code window,
  APU prints the instruction for the original chat. No new Claude process starts.

APU reserves a single attempt per session snapshot before external work. It
checks the binding again after feedback. A changed trace holds delivery. A
second call for the same snapshot points to the earlier case without dispatch.
If manual instructions were lost, the same call can reproduce them after
checking the session and original instruction digest.
Inspect the original thread before retrying after a crash, timeout or uncertain
acknowledgment. `--timeout` sets seconds per operation (default 300, maximum
3600, with catalog lookup and queue submission capped at 30).

### Feedback and failure handling

Automatic routing uses a local read-only Autowork request for technical advice,
a plan or specification review with `--subject`, or an implementation review
with that anchor and one or more `--target` files. Select a route with
`--feedback answer|plan|spec|implementation` or skip it with `--feedback none`.
Routine tests go directly to the agent. All review files must be in the workspace.

APU checks catalog eligibility, command exit, workflow state and the saved
decision and receipt against the request, method, revision and result. A
matching result is advisory evidence. The agent receives its location and
digest for verification. Missing methods, missing inputs, unavailable tools,
holds, failed runs and unverified results enter the backlog separately.
APU accepts receipts in the workspace or the user's Autowork requests directory.
Set `AUTOWORK_LOG_DIR` when using a custom external log directory.
Physical observations and unclassified holds also appear as distinct entries
when no method fits. They never authorize an automated stand-in for a person.
Credential and approval holds stay in the case history. They require the
existing access or decision process and are excluded from the capability backlog.
When feedback fails, the original agent still receives instructions to run
local checks and try a different authorized approach.

### Review a case

```console
apu unblock --list cases
apu unblock --list overrides
apu unblock --list backlog
apu unblock --show CASE
apu unblock --revisit CASE --note "Hardware access is now required for this check."
apu unblock --resolve-gap CASE --note "Verified the new reviewer against the fixture."
apu unblock --record CASE --result completed --note "The repaired export opened with all 23 rows."
```

Replace `CASE` with the printed `unblock-...` ID. The override register and
grouped capability backlog are views of private cases in
`APU_HOME/behavior/unblock`. Transcript-backed cases link to their incident and
diagnosis. Cloud cases with `attribution.evidence` set to `report-only` leave
both IDs null.
The override basis distinguishes technical advice, routine verification and
independent work after a failed consultation. Uncertain deliveries stay in
the case list. Notes preserve the original assessment. Closing a gap
affects only that occurrence. A reported result (`completed`, `blocked` or
`failed`) is separate from dispatch and from any verified human approval.
After checking that an interrupted process has ended, `--record` can reconcile
a stranded reservation without resending the request.
Use `--json` for structured output. Exit 0 indicates a normal operation or
handoff, 1 an error, 2 a hold or manual continuation, and 3 an uncertain
delivery. Invalid CLI syntax also exits 2.

## Behavioral pressure watch

The live watcher detects likely `primary-agent-autonomy-loss` in existing Codex
and Claude Code JSONL sessions. Automatic attribution requires exactly one
provider to have exactly one incomplete session whose normalized working
directory matches the current directory and whose last event is no more than
ten minutes old:

```console
apu-event "asked me to approve a reversible filename choice"
apu wtf
# Run the exact apu-intervene --diagnosis ... command printed by the diagnosis.
```

Use `--provider codex|claude-code` and `--session-id` to resolve an ambiguity
explicitly. If the supplied session belongs to another working directory, if
multiple providers qualify, or if selection finds zero or multiple fresh
incomplete matches, APU returns `no_attribution` with a bounded reason code and
exits nonzero. It never falls back to a recent session from another project or
provider.

`apu wtf` (also `apu-wtf`) reuses the latest marked incident only when it
matches the current directory, or the directory supplied with `--cwd`, and
every explicit provider/session selector. Otherwise it selects one fresh,
incomplete run in that directory. `--fresh` forces a new snapshot of the run;
`--trace-root` also forces fresh selection. Use `--incident ID` to inspect a
specific saved incident from any directory. It cannot be combined with
`--fresh`, `--cwd`, `--session-id`, or `--trace-root`.

Both commands explain the result and show the session, directory, evidence
location, possible causes, and saved diagnosis. Matching instruction rules
are clues rather than proof of causation. A continuation command includes
`--diagnosis ID`, so another diagnosis cannot redirect it to a different
incident. Insufficient evidence prompts you to describe the stop; possible
barriers prompt review instead of continuation. Selection failures explain
how to resolve the mismatch or ambiguity. `--json` retains the existing
diagnosis and attribution-error formats.

`apu wtf` also recognizes requests that hand testing or verification back to the
user (`user-verification-gate`). This is a possible workflow failure, not proof
that every human check is unnecessary. Its v2 recovery instruction applies to
CLI, API, data, artifact and UI work: the agent must run feasible authorized
checks, diagnose and fix failures, retain evidence, and separate its verification
from human acceptance. Missing physical access, subjective judgment and other
real barriers remain barriers; independent work should not wait on them. No UX
review mode is required. Existing v1 diagnoses retain their original prompts.

This is corrective guidance, not an autonomous test runner or a guarantee of
agent compliance. APU's operator-attested recovery result remains distinct from
task verification and must not become a prerequisite for unrelated work.

`apu ezpz` (also `apu-ezpz`) prepares recovery when the requested outcome is
still unresolved: the agent stopped early, repeated an ineffective approach,
or handed routine work and approval requests back to you. It marks a fresh
incident with `operator-requested-recovery` and reports `recovery-requested`,
not a proven diagnosis. The optional description identifies what still needs
fixing and travels with the continuation.

The `primary-agent-outcome-recovery-v2` instruction tells the agent to verify
the actual behavior, test its suspected cause, change an ineffective approach,
and act within existing authorization. Tests passing or a process being healthy
are supporting evidence, not proof that the user's task works. Necessary human
actions remain explicit and unverified until their results are known.

Normal output includes the recovery instruction and the exact incident-bound
continuation command. `--prompt` prints only that instruction for use in the
selected chat; it cannot be combined with `--json`. Neither form launches an
agent. Selection remains exact to the working directory and provider. If the
agent already ended its turn, use `--session-id` to select that fresh session
explicitly. Automatic selection does not guess between idle chats.

Barrier evidence still takes precedence: `possible-legitimate-barrier` blocks
both prompt-only output and `apu-intervene`. Old `easy-decision-gate` incidents
retain their original template. Saved diagnosis hashes bind the specific
instruction and operator report used by the continuation.

```console
apu ezpz
apu ezpz "tests pass but the voice command still does not work"
apu ezpz "keeps trying the same restart without new evidence" --prompt
apu ezpz "asked me to approve a reversible filename choice" --session-id SESSION_ID
# Run the exact apu-intervene --diagnosis ... command printed by the diagnosis.
```

`apu-intervene` resumes a non-interactive Codex session directly;
for Codex Desktop and Claude Code sessions it records and prints the exact
provider continuation because APU cannot inject into the desktop process.
Claude Code transcripts do not reliably distinguish interactive CLI runs from
`--print`, so their continuations always require `--execute`. Add `--dry-run`
to only record the proposed action. An executed continuation is recorded as
`resumed`, with `turn_completed` tracking an observed Codex turn-end marker
(null when not observed through that transport) and `outcome_verification:
unverified`. A model turn ending does not mark the task completed. After
checking the actual result, record the outcome as an operator attestation:

```console
apu-intervene --result completed
```

Before it constructs or launches a continuation, `apu-intervene` re-reads the
exact trace and proves that its provider, session ID, and working directory
still match the incident. It also rejects any diagnosis whose
`durable_policy_mutation` value is not exactly `false`. The mutating `apu apply`
command keeps its strict session gate and is provider-neutral: it binds to one
fresh, incomplete Codex or Claude Code session in the exact working directory,
fails closed on ambiguity, and accepts `--provider`, `--session-id`,
`--trace-root`, and `--cwd` like the incident commands.

Watcher state is explicit and never starts a background service. Its health
output names both supported providers and includes per-provider attribution
time, ambiguity count, and heartbeat plus package version and build hash; it
contains no session ID, trace path, cwd, or transcript content:

```console
apu-watch
apu-watch autonomy-loss --disable
apu-watch autonomy-loss --enable
```

Incident artifacts keep the provider, operator's short description, session
identity, nearby record hashes/types, runtime-setting labels, and active surface
hashes. They do not persist nearby messages, reasoning, tool inputs or outputs,
base instructions, or environment content. `request-substitution` identifies a
different task being substituted for the requested one. A denial produced by
provider permissions or a user-authored hook is an `operator-designed-gate`
barrier and suppresses automatic intervention. Interventions are temporary
session instructions and never rewrite durable policy.

## Execution evidence plane

APU normalizes provider execution records into three content-minimized evidence
classes: invocation, result, and repository-state observation. Provider message
bodies, reasoning, tool inputs, tool outputs, and command text are inspected only
in memory and never enter APU state. Stored records contain safe labels, hashes,
exit status, duration, correlation hashes, and optional Git state.

Evidence schema v3 is the default. It retains v2's selector provenance and
interprets typed Codex command-result envelopes, including explicit nonzero,
zero, running, and unknown statuses. Output bodies are never recursively
searched for embedded statuses. A nonzero sibling result dominates; opaque
siblings prevent a success claim. A tool response may finish while its command
is still running, so consumers use observation status as well as event type.

V1, v2, and v3 records remain in separate append-only routes; v3 uses
`behavior/evidence/v3`. Readers select v3's result status for the same Codex
source record without double-counting older interpretations. V3 also classifies
Codex `exec_command` and `functions.exec_command` requests using their `cmd`
argument. Existing `bash`, `shell`, and `shell_command` inputs still use
`command`. These are coarse test, Git, network, and shell labels; the classifier
does not interpret shell control flow or commands embedded in `exec` orchestration
code. Failed, running, and unknown results cannot count as passing tests.

Replaying an unclassified Codex execution request appends a distinct v3 record.
The reader selects one effective classification for the same source record;
only an absent classification may be filled in. Conflicting known classifications
or unrelated differences still fail closed. Snapshot boundaries may grow while
the immutable source record stays the same. Existing evidence bytes are never
rewritten. Audits reingest raw Codex traces when the requested writer version or
execution-command classification is missing, then reuse the evidence on later
runs. Evidence-only audits retain their existing projections until explicit
ingestion. Older v3 application builds that lack this correction rule reject
mixed legacy/corrected requests; use the current reader after replay.

For rollback, ingestion commands accept `--schema-version 1` or `2` with the
historical projection behavior. `apu-event`, `apu-wtf`, and `apu behavior audit`
expose `--evidence-schema-version`. Old readers see only their supported routes;
the current reader still prefers stored v3 records even if the writer is rolled
back. No version is silently coerced.

Codex command exits remain diagnostic observations, but single or repeated
nonzero exits alone cannot establish autonomy loss or permit recovery. Search
misses, for example, can legitimately return a nonzero exit. Independent
behavioral signals or an explicit recovery request are still required.

Ingest the most recent Codex session for the current repository, then inspect its
request/result reconciliation and verify that its source records still match the
captured transcript prefix:

```console
apu evidence ingest-codex --json
apu evidence show --provider codex --session-id SESSION_ID --verify --json
```

Provider lifecycle hooks can stream one JSON object on standard input. The hook
adapter projects only recognized metadata and discards unrecognized or sensitive
fields before the append-only record is written:

```console
apu evidence ingest-hook --provider claude-code --event PreToolUse
apu evidence ingest-hook --provider claude-code --event TaskCompleted --observe-state
```

`--observe-state` adds an independent Git observation after the hook event. It
stores the current commit/tree IDs, dirty state, and hashes of changed paths—not
the path names. Hooks remain lightweight; APU does not archive transcripts or
run a background worker. Incident attribution and the evidence contract both
support Codex and Claude Code.

## Bounded behavior audits

APU can audit recent session evidence for workflow failures without turning the
provider log directory into permanent memory:

```console
apu behavior audit
apu behavior audit --provider codex --since 12h --sessions 10 --max-bytes 64MiB
apu behavior audit --provider claude-code --since 7d
apu behavior audit --session-id SESSION_ID --json
apu behavior gate-cost --since 7d
```

`apu behavior gate-cost` reads the start-of-turn gate hook's decision log
(one content-free line per gate state write, plus the hook's prompt, tool, and
stop lines) and computes the I3 measure from the gate case record: per
objective, the completed turns that used only read-only tools while the gate
held a plan pending. Prompt excerpts in that log are dropped at parse time and
never stored. The audit joins the same log by default (`--gate-log PATH` to
point elsewhere, `--no-gate-log` to skip) and raises a
`read-only-turns-while-pending` finding for an audited session whose I3
exceeds the target of one.

The default scope is the current project, the last seven days, at most twenty
sessions, and at most 256 MiB of source records. Operator-marked incident
sessions are considered before ordinary recent sessions and may bypass the age
window, but never the session or byte caps. An exact `--session-id` may also
bypass age; there is intentionally no unbounded all-history option. At most
1,000 files per provider are opened for metadata inspection, with exact and
incident-marked sources considered first.

Both Codex and Claude Code history are discovered directly; no separate ingest
step is required. Claude discovery reads `CLAUDE_CONFIG_DIR/projects` (default:
`~/.claude/projects`), or `--claude-trace-root PATH`. `--trace-root` remains the
Codex override. Existing normalized evidence is also considered, with one audit
per provider/session and shared session and byte limits across providers.

Claude project attribution uses the latest explicit absolute `cwd` in transcript
records, never the directory slug. Only records bound to that working directory
contribute evidence. Subagent logs are excluded. Metadata discovery inspects at
most the last 1 MiB and 512 lines per Claude file; missing or conflicting metadata
is recorded as unavailable rather than triggering an unbounded fallback scan.
Selected transcripts are checked again before ingestion and hashed before any
evidence is appended. Files that grow beyond their selected byte budget, change
identity, or fail ingestion are skipped with a content-free reason. Their reserved
bytes still count toward the limit for that audit. Unchanged evidence is reused
and verified against its source.

The audit checks correlated tool requests/results, repeated identical failures,
permission denials, activity after completion, repository state at completion,
and whether a mutation made the last passing test stale. Replayable Codex and
Claude Code records are verified against their captured transcript prefix. Hook
records are
labeled `observed`, not promoted to `verified` merely because APU stored them.
Recorded credential, permission, destructive-action, external-side-effect, and
material-information barriers suppress behavioral incident findings rather than
counting them as autonomy failures.

Reports live under `APU_HOME/behavior/audits`. They store detector codes, safe
labels, hashes, evidence references, counts, and explicit incident-time versus
current-at-audit surface bindings. They do not store messages, reasoning,
commands, tool input/output bodies, environment content, changed path names, or
raw provider records. APU does not delete or archive provider logs.

Preview evidence retention, then explicitly apply the saved plan:

```console
apu behavior prune --out retention-plan.json
apu behavior prune --apply retention-plan.json
```

Save the preview outside `APU_HOME`. The default policy requires every event and
the file modification time to be older than thirty days. A reference to a session,
event ID, or evidence file in any saved APU JSON record pins all versions of that
session. This conservatively retains closed monitoring-window references too;
window closure alone does not establish safe early expiry. Unknown or malformed
evidence stays. Malformed reference records, links, or exceeded scan bounds stop
the operation. Bounds default to 20,000 directory entries and 256 MiB of data.

Apply rechecks the preview, journals intent, and deletes only whole eligible APU
evidence files. Repeating the same plan resumes interrupted deletion or returns
its completed receipt under `APU_HOME/.behavior-retention`. Audits, incident
recording, outcome appends, and evidence appends share an OS lock with pruning.
Do not run older APU versions or external state writers concurrently with apply.
Referenced reports and provider logs are preserved. Pruning is an explicit
operation; audits and the watcher never delete history automatically.

## Nightly review of manual test handoffs

The Dias pilot looks for a completed Claude Code or Codex turn that hands a
concrete test or build command back to the operator. A candidate needs a
verified source, an applicable request and evidence of local command access.
The audit records uncertainty when the evidence is incomplete. It checks up to
20 sessions and 256 MiB across the last seven days.

It also looks for a soak hold: a final message that holds back a deploy, merge
or push for a soak, burn-in or N-hour run, or asks the operator whether to go
ahead because the step would restart one. A soak is rarely the right gate for a
product still being built. A hold is a candidate only when the operator didn't
ask for the soak, didn't tell the agent to wait or not ship, and a shell
command succeeded in the same turn, which shows the agent could have shipped. A hold that mentions production or customers is recorded
as uncertain, since a soak can suit a shipped product. Soak holds reach the
morning report as manual handoffs. `show` names the handoff (`test-command` or
`soak-hold`) and, for a soak hold, quotes the sentences that held the work.

```console
apu behavior review run --cwd ABSOLUTE_DIAS_DIRECTORY
apu behavior review status
apu behavior review show REF
apu behavior review label REF useful
apu behavior review evaluate
```

Use the reference from the morning report or local status. `show` checks the
original completion record again. Labels can be `useful`, `dismissed` or
`unsure`. They measure the value of the reminder. Policy outcomes and recovery
attestations still use their existing commands.

On a Windows workstation set to Eastern time, register the daily 03:15 task
from PowerShell. Supply the Python executable from the installed APU
environment. The optional ledger path lets `evaluate` count verified reports.

```powershell
.\ops\windows\Register-NightlyReview.ps1 -Mode Enable -Workspace C:\work\dias -Pythonw C:\tools\apu\Scripts\pythonw.exe -DeliveryLedger C:\reports\apu-deliveries.json
.\ops\windows\Register-NightlyReview.ps1 -Mode Status
.\ops\windows\Register-NightlyReview.ps1 -Mode Disable
```

The task catches up when the workstation becomes available and retries a failed
run once. APU stores the private lookup table and the transferable
`summary.json` under `APU_HOME/behavior/review`. Only the latter goes to
Taskmaster. A missed run, failed audit or coverage gap can appear in the report.
A healthy audit with no new action stays quiet.

After 14 calendar nights or ten useful/dismissed ratings, `evaluate` reports
coverage, verified deliveries and ratings. It gives a usefulness rate with at
least five decisive ratings. Record the operator's decision with
`apu behavior review evaluate --decision continue|narrow|stop`. A useful
example can be attached with `--useful-ref REF`. Disable the scheduled task
and the Taskmaster collector opt-in when ending the pilot.

## Orca behavior evidence boundary

APU can consume a version-1 `lugos.autowork.behavior-delegation-receipt` as
redacted evaluation evidence. The importer verifies the receipt's canonical
hash, accepts adaptation tiers 0–4, and retains identity,
registry revision, applied-artifact hashes, safe telemetry, and structured
evaluation results. It rejects raw prompts, responses, reasoning, environment
content, credentials, unknown fields, and credential-shaped strings.

Current receipts distinguish the Autowork model route from the Orca harness
route. Both contribute to the receipt hash. The evidence keeps the Orca
route and the source hash. Earlier receipts without `autowork_route` remain
readable for tiers 0–2. Guarded and diagnostic receipts require both routes.
Applied hook hashes describe what ran. Importing a receipt grants no authority
to run a hook or approve a held change.

APU can then construct a content-addressed
`lugos.apu.lugos-orca.behavior-registry-candidate-patch`. Every proposal names
an exact Lugos Orca commit and behavior-tree hash, cites validated evidence from
that same revision, and has `requires_review: true` and
`apply_authorized: false`. This module has no provider launcher and no patch
application function: Autowork owns execution, and a human-reviewed Orca change
owns registry mutation.

The strict version-1 JSON schemas are installed under `share/apu/schemas` and
are also checked in at `schemas/behavior-evaluation-evidence.schema.json` and
`schemas/behavior-registry-candidate-patch.schema.json`.

## Intervention cases

Selected real-world cases where an audit finding should change agent behavior
live under `docs/cases/`. Each record names the measured repository, the
intervention surface, the before state as content-free counts, and the
definition of improvement the next step must prove against. The first case is
`docs/cases/2026-09-09-start-of-turn-gate.md`. Later cases are
`docs/cases/2026-10-17-manual-user-work.md` (repetitive manual user work) and
`docs/cases/2026-10-23-structured-codex-results.md` (structured Codex results).

A proven intervention becomes durable through the ordinary plan path rather
than a hand-run patch. The case's script renders the changed surface and a
reviewed plan whose precondition is the live file's hash:

```console
python incidents/scripts/gate_intervention_2026_09_09.py --plan build/gate-intervention
apu review build/gate-intervention/gate-intervention-plan.json
apu apply build/gate-intervention/gate-intervention-plan.json --provider claude-code
apu rollback RECEIPT
```

## Installation records and drift

`apu status` and `apu validate` re-hash every file an active installation wrote.
A file APU wrote fails when something else changes it later; a file APU only
adopted unchanged is not tracked for drift.

- **Install past an outside change.** `apu apply` stops before any write when
  the latest active installation of a file recorded a different hash than the
  file has now, naming the file and both hashes. If the change was intended,
  `apu apply PLAN --acknowledge-drift REASON` proceeds and records the reason on
  the new receipt.
- **Supersession.** While a later installation is active, an earlier one it
  continues (its recorded original equals the earlier installed hash) or
  acknowledged validates as `superseded by ...` instead of failing.
- **Retire a stale record.** `apu retire --receipt RECEIPT --reason TEXT` marks
  an installation `retired` without touching its receipt, backup or outcomes. It
  refuses when no other active installation covers the files (`--allow-uncovered`)
  or when the record still validates (`--force`). A retired installation can be
  rolled back only with `apu rollback --allow-retired`.

The RUNBOOK has the procedures and the exact reporting.

## Development

```console
python -m pip install -e ".[dev]"
pytest
apu --help
```

The product rationale is in [concept.md](concept.md), the behavior contract is
in [spec.md](spec.md), and implementation sequencing is in
[implementation-plan.md](implementation-plan.md). The system-level
optimizer direction (cascading audits, work-order prompts, guidance refresh,
package research) is in [roadmap.md](roadmap.md). For cross-system
installation, validation, and rollback procedures, see
[RUNBOOK.md](RUNBOOK.md).
