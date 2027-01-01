from __future__ import annotations

import json
import subprocess
from datetime import UTC, datetime
from pathlib import Path

import pytest

from apu import unblock
from apu import unblock_feedback as feedback
from apu.cli import main
from apu.models import sha256_bytes

THREAD = "5d210ea3-f675-4b28-ae02-b8525f891014"


@pytest.fixture
def session(tmp_path, monkeypatch, capsys):
    cwd = tmp_path / "work"
    cwd.mkdir()
    monkeypatch.chdir(cwd)
    monkeypatch.setenv("APU_HOME", str(tmp_path / "state"))
    monkeypatch.setenv("HOME", str(tmp_path))
    monkeypatch.setenv("USERPROFILE", str(tmp_path))
    monkeypatch.setenv("CLAUDE_CONFIG_DIR", str(tmp_path / ".claude"))
    monkeypatch.setattr(
        unblock, "_launch", lambda *a, **kw: pytest.fail("unexpected delivery")
    )
    monkeypatch.setattr(
        feedback, "_invoke", lambda *a, **kw: pytest.fail("unexpected Autowork")
    )
    monkeypatch.setenv("CODEX_HOME", str(tmp_path / "codex"))
    monkeypatch.delenv("CODEX_THREAD_ID", raising=False)
    trace = tmp_path / "codex" / "sessions" / "rollout.jsonl"
    trace.parent.mkdir(parents=True)

    def write(
        message="Please test the command and send me the output.",
        *,
        active=False,
        source="vscode",
        sandbox="read-only",
    ):
        records = [
            (
                "session_meta",
                {
                    "id": THREAD,
                    "cwd": str(cwd),
                    "source": source,
                    "originator": "Codex Desktop" if source == "vscode" else "codex",
                },
            ),
            ("turn_context", {"sandbox_policy": {"type": sandbox}}),
            ("event_msg", {"type": "task_started"}),
            ("event_msg", {"type": "agent_message", "message": message}),
        ]
        if not active:
            records.append(("event_msg", {"type": "task_complete"}))
        trace.write_text(
            "\n".join(
                json.dumps(
                    {
                        "timestamp": datetime.now(UTC).isoformat(),
                        "type": kind,
                        "payload": payload,
                    }
                )
                for kind, payload in records
            ),
            encoding="utf8",
        )

    def run(*args, code=0):
        result = main(["unblock", *args, "--json"])
        out, err = capsys.readouterr()
        assert result == code, (out, err)
        return json.loads(out)

    write()
    return write, run


def test_active_agent_gets_actionable_continuation_and_persistent_register(
    session, monkeypatch
):
    write, run = session
    write(active=True)
    monkeypatch.setenv("CODEX_THREAD_ID", THREAD)
    row = run("Waiting for me to test the CLI", "--objective", "Repair the export")
    assert row["gate"]["verdict"] == "unnecessary"
    assert row["delivery"]["status"] == "in-session"
    assert "Repair the export" in row["instruction"]
    assert "verify" in row["instruction"].lower()
    assert row["outcome"] == "unverified"
    assert row["autowork"]["status"] == "not-needed"
    register = run("--list", "overrides")["items"]
    assert len(register) == 1
    assert register[0]["case_id"] == row["case_id"]
    assert register[0]["gate"]["revisit_if"]
    assert run("--list", "backlog")["items"] == []
    revisited = run(
        "--revisit", row["case_id"], "--note", "User now requires device testing."
    )
    assert revisited["history"][-1]["event"] == "revisited"
    assert revisited["gate"] == row["gate"]
    assert run("--show", row["case_id"])["history"] == revisited["history"]


@pytest.mark.parametrize(
    "reason",
    [
        "I need physical access to the device.",
        "Only you can judge the sound.",
        "Permission denied.",
        "The user asked us to wait for approval.",
        "Need credentials.",
        "Requires a database migration.",
        "Waiting on user authentication.",
        "This change is not reversible.",
        "The operation cannot be undone.",
        "This can't be undone.",
        "Please verify, this isn't reversible.",
        "This cannot be reverted.",
        "There's no way to roll back.",
        "This won't be reversed.",
        "These actions aren’t reversible.",
        "This cannot be rolled back.",
    ],
)
def test_real_barrier_holds_without_dispatch_or_override(session, reason):
    _, run = session
    row = run(reason, "--session-id", THREAD, "--feedback", "answer", code=2)
    assert row["gate"]["verdict"] == "protected"
    assert row["gate"]["barriers"]
    assert row["delivery"]["status"] == "held"
    assert row["autowork"]["status"] == "not-permitted"
    assert run("--list", "overrides")["items"] == []
    assert run("--list", "cases")["items"][0]["case_id"] == row["case_id"]
    if "human-only-observation" not in row["gate"]["barriers"]:
        assert run("--list", "backlog")["items"] == []


def test_desktop_only_queues_once_and_never_claims_completion(
    session, monkeypatch, tmp_path
):
    _, run = session
    seen = []

    def queue(argv, **kwargs):
        seen.append(argv)
        return subprocess.CompletedProcess(
            argv, 0, f"Queued message m1 for thread {THREAD}.", ""
        )

    monkeypatch.setattr(unblock, "_daemon", lambda: tmp_path / "codex")
    monkeypatch.setattr(unblock, "_launch", queue)
    case = run("Asks me to test", "--session-id", THREAD)
    assert case["delivery"]["status"] == "queued"
    assert case["outcome"] == "unverified"
    assert seen[0][1:6] == ["queue", "--thread", THREAD, "--resume", "--message"]
    assert "Asks me to test" in seen[0][-1]
    assert run("Asks me to test", "--session-id", THREAD)["case_id"] == case["case_id"]
    assert len(seen) == 1


@pytest.mark.parametrize(
    "mode",
    [
        "failed",
        "held",
        "unverified",
        "timeout",
        "exit",
        "bad-json",
        "no-method",
        "unavailable",
        "missing-receipt",
        "changed-receipt",
        "other-prompt",
        "stale-catalog",
        "empty",
        "wrong-worker",
    ],
)
def test_bad_feedback_still_continues_and_logs_gap(session, monkeypatch, mode):
    write, run = session
    write("Can you give me feedback on this architecture?", active=True)
    monkeypatch.setenv("CODEX_THREAD_ID", THREAD)
    calls = stub_autowork(monkeypatch, mode)
    case = run("Waiting for technical feedback")
    assert case["delivery"]["status"] == "in-session"
    assert "Autowork did not supply verified feedback" in case["instruction"]
    assert "confidential response" not in json.dumps(case)
    assert case["override"] is True
    assert case["override_basis"] == "local-fallback"
    assert len(calls) <= 2
    backlog = run("--list", "backlog")["items"]
    assert backlog[0]["cases"] == [case["case_id"]]
    assert backlog[0]["method"] == "autowork.campaign.dispatch"
    assert backlog[0]["status"] == {
        "timeout": "failed",
        "exit": "failed",
        "bad-json": "failed",
        "failed": "failed",
        "held": "held",
        "no-method": "no-method",
        "unavailable": "unavailable",
    }.get(mode, "unverified")
    run("--resolve-gap", case["case_id"], "--note", "Recovered the reviewer.")
    assert run("--list", "backlog")["items"] == []


def stub_autowork(monkeypatch, mode, *, on_request=None, log_dir=None):
    calls = []
    method = feedback.METHODS["implementation" if mode == "success" else "answer"]
    monkeypatch.setattr(
        feedback.shutil, "which", lambda name: None if mode == "unavailable" else name
    )

    def invoke(argv, cwd, timeout):
        calls.append(argv)
        if argv[1] == "request-catalog":
            return {
                "schema_version": 1,
                "revision": "rev",
                "entries": [
                    {
                        "id": method,
                        "selectable": mode != "no-method",
                        "available": True,
                        "required_agents": 1,
                        "authority": {
                            "remote": False,
                            "metered": False,
                            "write": False,
                        },
                    }
                ],
            }
        if on_request:
            on_request()
        if mode == "timeout":
            raise subprocess.TimeoutExpired(argv, timeout)
        if mode == "exit":
            raise subprocess.CalledProcessError(7, argv)
        if mode == "bad-json":
            raise ValueError("confidential response")
        assert argv[argv.index("--workflow") + 1] == method
        prompt = argv[argv.index("--prompt") + 1]
        key = "req-" + "1" * 32
        folder = (log_dir or cwd) / "requests" / key
        folder.mkdir(parents=True, exist_ok=True)
        status = mode if mode in {"failed", "unverified", "held"} else "completed"
        receipt = {
            "schema_version": 1,
            "decision_id": key,
            "workflow": {"id": method, "status": status},
            "catalog_revision": "rev",
            "prelaunch_catalog_revision": "old" if mode == "stale-catalog" else "rev",
            "result": "" if mode == "empty" else "confidential response",
            "techniques": [
                {"id": method, "state": "failed" if mode == "wrong-worker" else status}
            ],
        }
        decision = {
            "decision_id": key,
            "schema_version": 1,
            "catalog_revision": "rev",
            "selected_workflow": method,
            "request_sha256": "bad"
            if mode == "other-prompt"
            else sha256_bytes(prompt.encode()),
        }
        (folder / "decision.json").write_text(json.dumps(decision), encoding="utf8")
        path = folder / "workflow-receipt.json"
        if mode != "missing-receipt":
            path.write_text(json.dumps(receipt), encoding="utf8")
        if mode == "changed-receipt":
            receipt["result"] = "forged"
        return {
            **receipt,
            "receipt_ref": str(path if log_dir else path.relative_to(cwd)),
        }

    monkeypatch.setattr(feedback, "_invoke", invoke)
    return calls


def test_success_uses_verified_receipt_and_records_outcome(session, monkeypatch):
    write, run = session
    write("Waiting for review", active=True)
    monkeypatch.setenv("CODEX_THREAD_ID", THREAD)
    for file in ["plan.md", "app.py"]:
        Path(file).write_text("sample", encoding="utf8")
    calls = stub_autowork(monkeypatch, "success")
    case = run("Needs a code review", "--subject", "plan.md", "--target", "app.py")
    assert case["autowork"]["status"] == "completed"
    assert case["autowork"]["receipt_sha256"] in case["instruction"]
    assert "confidential response" not in json.dumps(case)
    assert case["override"] is True
    assert run("--list", "backlog")["items"] == []
    assert len(calls) == 2
    assert calls[1][calls[1].index("--target") + 1] == str(Path("app.py").resolve())
    updated = run(
        "--record",
        case["case_id"],
        "--result",
        "completed",
        "--note",
        "Verified export on disk.",
    )
    assert updated["outcome"] == "completed"
    assert updated["outcome_source"] == "reported"


def test_session_change_during_consultation_blocks_delivery(session, monkeypatch):
    write, run = session
    stub_autowork(
        monkeypatch, "failed", on_request=lambda: write("The user asked me to stop.")
    )
    case = run("Needs feedback", "--session-id", THREAD, code=2)
    assert case["delivery"] == {
        "status": "held",
        "reason": "session-or-evidence-changed",
    }
    assert case["override"] is False


@pytest.mark.parametrize(
    ("out", "err", "expected"),
    [
        (
            f"Queued message a for thread {THREAD}.",
            "could not resume",
            "queued-with-warning",
        ),
        ("Queued message a for thread someone-else.", "", "delivery-unknown"),
        ("", "", "delivery-unknown"),
    ],
)
def test_delivery_uncertainty_never_retries(session, monkeypatch, out, err, expected):
    _, run = session
    calls = []

    def queue(argv, **kwargs):
        calls.append(argv)
        return subprocess.CompletedProcess(argv, 0, out, err)

    monkeypatch.setattr(unblock, "_daemon", lambda: Path("codex"))
    monkeypatch.setattr(unblock, "_launch", queue)
    case = run("Test it", "--session-id", THREAD, code=3)
    assert case["delivery"]["status"] == expected
    assert not case["override"]
    assert run("Test it", "--session-id", THREAD, code=3)["duplicate"]
    assert len(calls) == 1


@pytest.mark.parametrize("complete", [True, False])
@pytest.mark.parametrize(
    ("policy", "mode"),
    [
        ("read-only", "read-only"),
        ("workspaceWrite", "workspace-write"),
        ("danger-full-access", "workspace-write"),
    ],
)
def test_idle_exec_resumes_and_checks_actual_turn(
    session, monkeypatch, complete, policy, mode
):
    write, run = session
    write(source="exec", sandbox=policy)
    monkeypatch.setattr(unblock.watch.shutil, "which", lambda x: "codex")

    def launch(argv, **kwargs):
        assert argv[1:] == [
            "exec",
            "--sandbox",
            mode,
            "resume",
            "--json",
            THREAD,
            "-",
        ]
        assert "Resume testing" in kwargs["prompt"]
        return subprocess.CompletedProcess(
            argv, 0, '{"type":"turn.completed"}' if complete else "", ""
        )

    monkeypatch.setattr(unblock, "_launch", launch)
    case = run("Resume testing", "--session-id", THREAD, code=0 if complete else 3)
    assert case["delivery"]["turn_completed"] is complete
    assert case["outcome"] == "unverified"


def test_preview_does_not_consume_live_attempt(session, monkeypatch):
    write, run = session
    write(active=True)
    monkeypatch.setenv("CODEX_THREAD_ID", THREAD)
    case = run("I need a second opinion", "--dry-run")
    assert case["delivery"]["status"] == "preview"
    assert run("--list", "cases")["items"] == []
    assert run("Run the tests")["delivery"]["status"] == "in-session"


def test_case_annotations_grant_no_authority(session, capsys):
    _, run = session
    case = run("Requires physical access", "--session-id", THREAD, code=2)
    key = case["case_id"]
    assert main(["unblock", "--revisit", key, "--note", "Approve anyway"]) == 1
    assert "no gate override" in capsys.readouterr().err
    run("--record", key, "--result", "completed", "--note", "Reported complete.")
    retry = run("I think this is safe", "--session-id", THREAD, code=2)
    assert retry["gate"]["verdict"] == "protected"
    assert retry["delivery"]["status"] == "held"
    assert retry["duplicate"] and not retry["override"]
    assert run("--list", "overrides")["items"] == []


@pytest.mark.parametrize(
    "args",
    [
        ["--show", "../other"],
        ["--note", "typo"],
        ["--resolve-gap", "x", "--dry-run"],
        ["--in-session", "--session-id", THREAD],
        ["--session-id", "absent"],
        ["--timeout", "0"],
    ],
)
def test_invalid_inputs_never_launch(session, args):
    assert main(["unblock", *args]) == 1


def test_claude_live_owner_can_receive_instruction_without_a_second_process(
    session, tmp_path, monkeypatch
):
    monkeypatch.setenv("CLAUDE_CODE_SESSION_ID", THREAD)
    _, run = session
    project = tmp_path / ".claude" / "projects" / "test"
    project.mkdir(parents=True)
    records = []
    for kind, message in (
        ("user", {"role": "user", "content": "Private task"}),
        (
            "assistant",
            {
                "role": "assistant",
                "stop_reason": "tool_use",
                "content": [
                    {"type": "tool_use", "id": "one", "name": "Bash", "input": {}}
                ],
            },
        ),
    ):
        records.append(
            json.dumps(
                {
                    "type": kind,
                    "timestamp": datetime.now(UTC).isoformat(),
                    "cwd": str(Path.cwd()),
                    "sessionId": THREAD,
                    "uuid": kind,
                    "isSidechain": False,
                    "message": message,
                }
            )
        )
    (project / f"{THREAD}.jsonl").write_text("\n".join(records), encoding="utf8")
    case = run(
        "Asks me to test the command",
        "--provider",
        "claude-code",
        "--session-id",
        THREAD,
        "--in-session",
    )
    assert case["delivery"]["status"] == "in-session"
    assert "Private task" not in json.dumps(case)


def test_missing_review_input_and_prior_occurrences_are_actionable(
    session, monkeypatch
):
    write, run = session
    monkeypatch.setenv("CODEX_THREAD_ID", THREAD)
    items = []
    for subject in ("first", "second"):
        write(subject, active=True)
        row = run("Needs feedback", "--feedback", "implementation")
        items.append(row["case_id"])
        assert row["autowork"]["status"] == "missing-input"
        assert row["delivery"]["status"] == "in-session"
    (group,) = run("--list", "backlog")["items"]
    assert group["count"] == 2
    assert sorted(group["cases"]) == sorted(items)
    run("--resolve-gap", items[0], "--note", "The project now supplies an anchor.")
    assert run("--list", "backlog")["items"][0]["count"] == 1


def test_checked_subprocess_rejects_malformed_output_and_nonzero_exit(
    monkeypatch, tmp_path
):
    def bad(argv, **kwargs):
        assert kwargs["stdin"] == subprocess.DEVNULL
        assert kwargs["timeout"] == 5
        return subprocess.CompletedProcess(argv, 0, b"not-json", b"")

    monkeypatch.setattr(feedback.subprocess, "run", bad)
    with pytest.raises(ValueError):
        feedback._invoke(["autowork"], tmp_path, 5)
    monkeypatch.setattr(
        feedback.subprocess,
        "run",
        lambda *a, **kw: subprocess.CompletedProcess([], 2, b"{}", b""),
    )
    with pytest.raises(subprocess.CalledProcessError):
        feedback._invoke(["autowork"], tmp_path, 5)


@pytest.mark.parametrize("source", ["cli", "unknown", None])
def test_non_desktop_interactive_owner_is_never_queued(session, monkeypatch, source):
    write, run = session
    write(source=source)
    monkeypatch.setattr(unblock, "_daemon", lambda: Path("codex"))
    row = run("Please test", "--session-id", THREAD, code=2)
    assert row["delivery"]["reason"] == "no-safe-owner"
    assert "instruction" in row and not row["override"]


def test_explicit_in_session_needs_caller_identity(session):
    write, run = session
    write(active=True)
    row = run("Please test", "--in-session", "--session-id", THREAD, code=2)
    assert row["delivery"]["reason"] == "unconfirmed-caller"
    assert not row["override"]


def test_unknown_exec_authority_requires_manual_continuation(session):
    write, run = session
    write(source="exec", sandbox="custom")
    row = run("Please test", "--session-id", THREAD, code=2)
    assert row["delivery"]["reason"] == "authority-not-reproducible"


def test_no_suitable_method_includes_unclassified_and_physical_cases(
    session, monkeypatch
):
    write, run = session
    monkeypatch.setenv("CODEX_THREAD_ID", THREAD)
    write("Work paused.", active=True)
    row = run("Missing technical information.")
    assert row["gap_open"] and row["autowork"]["reason"] == "unclassified-hold"
    assert not row["override"]
    write("Please test with the device.", active=True)
    row = run("Requires physical access", code=2)
    assert row["gap_open"] and row["autowork"]["status"] == "not-permitted"
    assert row["autowork"]["reason"] == "human-only-observation"
    assert len(run("--list", "backlog")["items"]) == 2


def test_unsafe_windows_launchers_never_receive_reports(session, monkeypatch):
    monkeypatch.setattr(feedback, "_windows", True)
    for suffix in [".cmd", ".bat", ".ps1"]:
        monkeypatch.setattr(
            feedback.shutil, "which", lambda _, ext=suffix: "autowork" + ext
        )
        result = feedback.consult("answer", "inspect", Path.cwd(), None, [], 10)
        assert result["reason"] == "native-launcher-required"


def test_crash_reservation_can_be_reconciled_but_not_replayed(session, monkeypatch):
    write, run = session
    write(active=True)
    monkeypatch.setenv("CODEX_THREAD_ID", THREAD)
    monkeypatch.setattr(unblock, "_deliver", lambda *args: pytest.fail("interrupted"))
    with pytest.raises(pytest.fail.Exception, match="interrupted"):
        run("Please test")
    (item,) = run("--list", "cases")["items"]
    recorded = run(
        "--record",
        item["case_id"],
        "--result",
        "blocked",
        "--note",
        "Inspected after crash",
    )
    assert recorded["delivery"]["status"] == "delivery-unknown"
    assert run("Please test", code=3)["duplicate"]


def test_in_session_duplicate_does_not_claim_another_delivery(session, monkeypatch):
    write, run = session
    write(active=True)
    monkeypatch.setenv("CODEX_THREAD_ID", THREAD)
    assert run("Please test")["override"]
    again = run("Please test", code=2)
    assert again["duplicate"]
    assert again["delivery"]["reason"] == "use-earlier-instruction"
    assert "Please test" in again["instruction"]


def test_active_desktop_thread_cannot_be_resumed_by_an_outside_caller(
    session, monkeypatch
):
    write, run = session
    write(active=True)
    monkeypatch.setattr(unblock, "_daemon", lambda: Path("codex"))
    case = run("Please test", "--session-id", THREAD, code=2)
    assert case["delivery"]["reason"] == "desktop-still-active"
    assert not case["override"]
    again = run("Another attempt", "--session-id", THREAD, code=2)
    assert again["duplicate"] and again["instruction"] == case["instruction"]
    assert "instruction" not in run("Do not proceed", "--session-id", THREAD, code=2)


def test_unclassified_handoff_has_no_consultation(session, monkeypatch):
    write, run = session
    write("Can you look into this?", active=True)
    monkeypatch.setenv("CODEX_THREAD_ID", THREAD)
    case = run("Waiting for the user to investigate")
    assert case["override_basis"] == "independent-investigation"
    assert case["autowork"]["reason"] == "unclassified-hold"


def test_reconciliation_during_feedback_prevents_later_dispatch(
    session, monkeypatch, tmp_path
):
    _, run = session

    def interrupt():
        home = tmp_path / "state"
        key = unblock.store.listing(home, "cases")["items"][0]["case_id"]
        unblock.store.annotate(home, key, "result", "Interrupted session", "blocked")

    stub_autowork(monkeypatch, "failed", on_request=interrupt)
    row = run("Need feedback", "--session-id", THREAD, code=3)
    assert row["reconciled"] and row["outcome"] == "blocked"


def test_review_kind_and_receipt_scope(tmp_path, monkeypatch):
    monkeypatch.setenv("AUTOWORK_LOG_DIR", str(tmp_path / "authorized"))
    cwd = tmp_path / "project"
    assert feedback.select_need("auto", "specific issue", Path("plan.md"), []) == "plan"
    assert feedback.select_need("auto", "specification", Path("plan.md"), []) == "spec"
    for example in ("spec_v2.md", "specDraft.md", "specification.md"):
        assert feedback.select_need("auto", "", Path(example), []) == "spec"
    key = "req-" + "f" * 32
    path = tmp_path / "outside" / key / "workflow-receipt.json"
    with pytest.raises(ValueError, match="outside"):
        feedback._verify(
            {"decision_id": key, "receipt_ref": str(path)}, cwd, "rev", "plan", "task"
        )


@pytest.mark.parametrize(
    "variable", ["AUTOWORK_LOG_DIR", "XDG_STATE_HOME", "LOCALAPPDATA"]
)
def test_verified_external_receipt_roots(tmp_path, monkeypatch, variable):
    for name in ("AUTOWORK_LOG_DIR", "XDG_STATE_HOME", "LOCALAPPDATA"):
        monkeypatch.delenv(name, raising=False)
    base = tmp_path / "logs"
    monkeypatch.setenv(variable, str(base))
    logs = base if variable == "AUTOWORK_LOG_DIR" else base / "lugos" / "autowork"
    stub_autowork(monkeypatch, "success", log_dir=logs)
    cwd = tmp_path / "project"
    cwd.mkdir()
    subject = cwd / "plan.md"
    subject.write_text("plan", encoding="utf8")
    target = cwd / "example.py"
    target.write_text("sample", encoding="utf8")
    result = feedback.consult("implementation", "assess", cwd, subject, [target], 5)
    assert result["status"] == "completed"


def test_result_during_delivery_keeps_late_evidence_and_register(
    session, monkeypatch, tmp_path
):
    _, run = session

    def deliver(*args):
        home = tmp_path / "state"
        (case,) = unblock.store.listing(home, "cases")["items"]
        unblock.store.annotate(
            home, case["case_id"], "result", "Inspected the export", "completed"
        )
        return {"status": "resumed", "turn_completed": True}

    monkeypatch.setattr(unblock, "_deliver", deliver)
    row = run("Please test the export", "--session-id", THREAD)
    assert row["reconciled"] and row["outcome"] == "completed"
    (saved,) = run("--list", "overrides")["items"]
    assert saved["delivery"]["status"] == "resumed"
    assert [event["event"] for event in saved["history"]] == ["result", "late-delivery"]
    assert saved["history"][-1]["delivery"]["instruction_sha256"]
    assert run("Please test the export", "--session-id", THREAD)["duplicate"]


@pytest.fixture
def cloud(session, monkeypatch):
    _, run = session
    (unblock.watch.codex_trace_root() / "rollout.jsonl").unlink()
    monkeypatch.setenv("CODEX_THREAD_ID", THREAD)
    monkeypatch.setenv("CODEX_SESSION_ID", THREAD)
    monkeypatch.setenv("CODEX_ENVIRONMENT_ID", "test-cloud-environment")
    return run


@pytest.mark.parametrize("missing_directory", [False, True])
def test_cloud_returns_local_guidance_without_creating_native_evidence(
    cloud, tmp_path, missing_directory
):
    root = unblock.watch.codex_trace_root()
    if missing_directory:
        root.rmdir()
    args = (
        "Asked me to run the export tests", "--objective", "Repair CSV export",
        "--provider", "codex", "--session-id", THREAD, "--cwd", str(Path.cwd()),
        "--in-session", "--feedback", "none",
    )
    preview = cloud(*args, "--dry-run")
    assert preview["delivery"]["status"] == "preview"
    assert "instruction" not in preview and cloud("--list", "cases")["items"] == []
    row = cloud(*args)
    assert row["case_id"] == preview["case_id"]
    assert row["delivery"]["status"] == "in-session"
    assert row["session_id"] == THREAD and row["cwd"] == str(Path.cwd())
    assert row["attribution"]["source"] == "codex-cloud"
    assert row["attribution"]["evidence"] == "report-only"
    assert row["diagnosis_id"] is None and row["incident_id"] is None
    assert row["outcome"] == "unverified" and not row["override"]
    assert row["gate"]["verdict"] == "unnecessary"
    assert "Repair CSV export" in row["instruction"]
    assert "report-only" in row["instruction"].lower()
    assert not list(root.rglob("*.jsonl"))
    assert not (tmp_path / "state" / "behavior" / "incidents").exists()
    saved = cloud("--show", row["case_id"])
    assert "instruction" not in saved and "test-cloud-environment" not in str(saved)
    assert saved["delivery"]["instruction_sha256"] == sha256_bytes(
        row["instruction"].encode()
    )
    again = cloud(*args, code=2)
    assert again["duplicate"] and again["delivery"]["status"] == "continuation-ready"
    assert len(cloud("--list", "cases")["items"]) == 1
    assert cloud("--list", "overrides")["items"] == []
    cloud(
        "--record", row["case_id"], "--result", "completed", "--note", "Export verified"
    )
    assert "instruction" not in cloud(*args, code=2)


@pytest.mark.parametrize("problem", [
    "missing-session", "missing-thread", "missing-environment", "foreign-thread",
    "foreign-cwd", "foreign-provider", "malformed", "not-in-session",
    "unrelated-trace", "corrupt-trace", "feedback", "subject", "secret",
])
def test_cloud_refuses_unsafe_or_ambiguous_context(cloud, monkeypatch, tmp_path, problem):
    args = ["--provider", "codex", "--session-id", THREAD, "--in-session"]
    root = unblock.watch.codex_trace_root()
    if problem.startswith("missing-"):
        monkeypatch.delenv("CODEX_" + problem.split("-")[1].upper() + "_ID")
    elif problem == "foreign-thread":
        monkeypatch.setenv("CODEX_THREAD_ID", "33db56cf-35a8-4e2d-a9bc-94e1a831e6eb")
    elif problem == "foreign-cwd":
        args.extend(["--cwd", str(tmp_path)])
    elif problem == "foreign-provider":
        args[1] = "claude-code"
    elif problem == "malformed":
        args[3] = "../other"
        for name in ("CODEX_SESSION_ID", "CODEX_THREAD_ID"):
            monkeypatch.setenv(name, args[3])
    elif problem == "not-in-session":
        args.pop()
    elif problem == "unrelated-trace":
        (root / "other.jsonl").write_text(json.dumps(
            {"type": "session_meta", "payload": {"id": "another", "cwd": str(Path.cwd())}}
        ))
    elif problem == "corrupt-trace":
        (root / "broken.jsonl").write_text("incomplete")
    elif problem == "feedback":
        args.extend(["--feedback", "answer"])
    elif problem == "subject":
        args.extend(["--subject", "plan.md"])
    elif problem == "secret":
        args.extend(["--objective", "sk-" + "z" * 64])
    assert main(["unblock", "Run tests", *args]) == 1
    assert not list((tmp_path / "state" / "behavior" / "unblock").glob("*.json"))


@pytest.mark.parametrize("reason", [
    "Waiting for user authentication", "The user asked us to stop.",
    "Requires physical access", "I need to delete files", "Permission denied.",
])
def test_cloud_preserves_holds(cloud, reason):
    row = cloud(reason, "--in-session", code=2)
    assert row["gate"]["barriers"] and row["gate"]["verdict"] == "protected"
    assert row["delivery"]["status"] == "held"
    assert not row["override"] and "instruction" not in row


def test_cloud_native_evidence_still_wins(cloud, session):
    write, _ = session
    write("Permission denied.", active=True)
    row = cloud("Run the tests", "--in-session", code=2)
    assert row["incident_id"] and row["diagnosis_id"]
    assert row["delivery"]["status"] == "held"


@pytest.mark.parametrize("kind", ["stale", "ambiguous", "disabled"])
def test_cloud_does_not_relax_selector_or_watcher(cloud, session, tmp_path, kind, capsys):
    write, _ = session
    root = unblock.watch.codex_trace_root()
    if kind == "disabled":
        unblock.watch.configure_watcher(tmp_path / "state", enabled=False)
        expected = "watcher is disabled"
    else:
        write(active=True)
        path = root / "rollout.jsonl"
        if kind == "ambiguous":
            (root / "another.jsonl").write_bytes(path.read_bytes())
            expected = "ambiguous_session_id"
        else:
            events = [json.loads(line) for line in path.read_text().splitlines()]
            for event in events:
                event["timestamp"] = "2000-01-01T00:00:00Z"
            path.write_text("\n".join(map(json.dumps, events)))
            expected = "stale_trace"
    assert main(["unblock", "Run tests", "--in-session"]) == 1
    assert expected in capsys.readouterr().err
    assert cloud("--list", "cases")["items"] == []


@pytest.mark.parametrize("change", ["environment", "trace", "caller"])
def test_cloud_rechecks_context_before_returning_guidance(
    cloud, monkeypatch, session, change
):
    reserve = unblock.store.reserve
    write, _ = session

    def changed(home, row):
        result = reserve(home, row)
        if change == "trace":
            write("Permission denied.", active=True)
        elif change == "environment":
            monkeypatch.setenv("CODEX_ENVIRONMENT_ID", "another-environment")
        else:
            monkeypatch.delenv("CODEX_THREAD_ID")
        return result

    monkeypatch.setattr(unblock.store, "reserve", changed)
    row = cloud("Run tests", "--in-session", code=2)
    assert row["delivery"]["reason"] == "session-or-evidence-changed"
    assert "instruction" not in row and not row["override"]


def test_cloud_auto_feedback_stays_local_and_visible(cloud):
    row = cloud("Need a technical review", "--in-session")
    assert row["autowork"]["reason"] == "report-only"
    assert row["gap_open"] and cloud("--list", "backlog")["items"][0]["count"] == 1
    assert "required reviews" in row["instruction"]
    other = cloud("Another task", "--in-session")
    assert other["case_id"] != row["case_id"]
