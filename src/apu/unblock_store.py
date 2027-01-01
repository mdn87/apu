"""Private unblock cases. The register and backlog are views of the same records."""

from __future__ import annotations

import json
import re
from datetime import UTC, datetime
from pathlib import Path

from .behavior_lock import behavior_lock
from .state import write_json_atomic
from .work_orders import find_secret_spans


def now() -> str:
    return datetime.now(UTC).isoformat().replace("+00:00", "Z")


def _path(home: Path, key: str) -> Path:
    if not re.fullmatch(r"unblock-[0-9a-f]{32}", key):
        raise ValueError("invalid unblock case id")
    return home / "behavior" / "unblock" / f"{key}.json"


def load(home: Path, key: str) -> dict:
    path = _path(home, key)
    if not path.is_file() or path.is_symlink():
        raise ValueError("no such unblock case")
    value = json.loads(path.read_text(encoding="utf-8"))
    if value["case_id"] != key or value["schema_version"] != 1:
        raise ValueError("invalid unblock record")
    return value


def reserve(home: Path, case: dict) -> dict | None:
    """Reserve before dispatch. An interrupted attempt must never auto-replay."""
    with behavior_lock(home):
        path = _path(home, case["case_id"])
        if path.exists():
            return load(home, case["case_id"])
        write_json_atomic(path, case)
        return None


def save(home: Path, case: dict) -> dict | None:
    with behavior_lock(home):
        # A manual crash reconciliation may have closed this reservation.
        current = load(home, case["case_id"])
        if current["delivery"]["status"] != "reserved":
            # A result can arrive while the launcher waits for the provider.
            # Preserve that report and the eventual delivery as separate facts.
            if (
                "instruction_sha256" in case["delivery"]
                and current["delivery"].get("reason") == "manually-reconciled"
            ):
                current["history"].append(
                    {
                        "event": "late-delivery",
                        "at": now(),
                        "delivery": case["delivery"],
                    }
                )
                for field in ("delivery", "override", "override_basis"):
                    if field in case:
                        current[field] = case[field]
                if current["autowork"]["status"] == "not-needed":
                    current["autowork"] = case["autowork"]
                    current["gap_open"] = case["gap_open"]
                write_json_atomic(_path(home, case["case_id"]), current)
            return {**current, "reconciled": True}
        write_json_atomic(_path(home, case["case_id"]), case)
        return None


def annotate(home: Path, key: str, event: str, note: str, result: str | None) -> dict:
    if not note.strip() or len(note) > 1000 or find_secret_spans(note):
        raise ValueError("supply a short non-sensitive evidence note with --note")
    with behavior_lock(home):
        row = load(home, key)
        if row["delivery"]["status"] == "reserved":
            if not result:
                raise ValueError(
                    "inspect the interrupted attempt before reporting a result"
                )
            row["delivery"] = {
                "status": "delivery-unknown",
                "reason": "manually-reconciled",
            }
        if event == "revisited" and not row["override"]:
            raise ValueError("this case has no gate override")
        if event == "gap-resolved" and not row["gap_open"]:
            raise ValueError("this case has no open capability gap")
        change = {"at": now(), "event": event, "note": note}
        if result:
            change["result"] = result
            row["outcome"] = result
            row["outcome_source"] = "reported"
        if event == "gap-resolved":
            row["gap_open"] = False
        row["history"].append(change)
        write_json_atomic(_path(home, key), row)
        return row


def listing(home: Path, view: str) -> dict:
    items = []
    groups = {}
    for path in (home / "behavior" / "unblock").glob("unblock-*.json"):
        row = load(home, path.stem)
        if view == "overrides" and not row["override"]:
            continue
        if view == "backlog":
            if not row["gap_open"]:
                continue
            feedback = row["autowork"]
            key = (
                feedback["need"],
                feedback["method"],
                feedback["status"],
                feedback["reason"],
            )
            group = groups.setdefault(
                key,
                {
                    "need": key[0],
                    "method": key[1],
                    "status": key[2],
                    "reason": key[3],
                    "count": 0,
                    "cases": [],
                },
            )
            group["count"] += 1
            group["cases"].append(row["case_id"])
        else:
            items.append(row)
    if view == "backlog":
        items = sorted(groups.values(), key=lambda item: (-item["count"], item["need"]))
    else:
        items.sort(key=lambda item: item["created_at"], reverse=True)
    return {"view": view, "items": items}
