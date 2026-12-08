#!/usr/bin/env python3
"""Review ledger tool. Python 3 standard library only.

The ledger is three files in the directory that holds this script:

  runs.jsonl      one event per line: a review run starts, a review run ends
  findings.jsonl  one event per line: a finding is raised, a finding changes state
  checks.md       one block per defect class: the check that later reviews run

Both .jsonl files are append-only. The current state of a run or a finding is
computed by reading its events in order. Counters are computed, never stored.

Run `python3 ledger.py <command> --help` for the arguments of a command.
JSON input is read from the file given with --json, or from standard input
when --json is "-".
"""

import argparse
import datetime
import fnmatch
import json
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
RUNS = HERE / "runs.jsonl"
FINDINGS = HERE / "findings.jsonl"
CHECKS = HERE / "checks.md"

SEVERITIES = ("high", "medium", "low")
RUN_KINDS = ("code", "design", "follow-up")
ENTRY_EVIDENCE = ("present", "absent", "failed")
CHECK_RESULTS = ("found", "not-found", "not-run")
CHECK_STATUSES = ("candidate", "active", "mandatory", "mechanized", "retired", "rejected")
DISMISS_REASONS = (
    "false-positive", "not-applicable", "accepted-risk", "wont-fix",
    "mitigated-elsewhere", "by-design", "known-issue",
)

# A finding in one of these states still needs work.
ACTIVE_STATES = ("open", "confirmed", "partly-fixed", "regressed")

TRANSITIONS = {
    "open": ("confirmed", "rejected", "duplicate", "dismissed", "absent"),
    "confirmed": ("fixed", "partly-fixed", "dismissed", "duplicate", "absent"),
    "partly-fixed": ("fixed", "confirmed", "dismissed"),
    "fixed": ("regressed",),
    "regressed": ("fixed", "partly-fixed", "dismissed"),
    "dismissed": ("open", "confirmed"),
    "rejected": ("open",),
    "duplicate": ("open",),
    "absent": ("open", "confirmed", "fixed"),
}

# Fields a state change must carry, by target state.
REQUIRED_ON_ENTRY = {
    "confirmed": ("verified_by", "independent", "evidence_checked"),
    "rejected": ("verified_by", "independent", "refuting_evidence"),
    "fixed": ("fix_ref", "verified_in_run"),
    "partly-fixed": ("fix_ref", "verified_in_run", "remaining"),
    "dismissed": ("reason", "justification", "by", "premise", "recheck_when"),
    "duplicate": ("duplicate_of",),
    "absent": ("last_seen_run",),
    "regressed": ("reintroduced_by", "seen_in_run"),
}

# Extra fields for a change that reopens a closed finding, by source state.
REQUIRED_TO_LEAVE = {
    "rejected": ("new_evidence",),
    "dismissed": ("premise_change",),
    "duplicate": ("why",),
    "absent": ("seen_in_run",),
}

RAISE_REQUIRED = (
    "class", "title", "anchor", "root_cause", "evidence",
    "consequence", "severity", "found_by",
)

CLASS_KEY = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")


class LedgerError(Exception):
    pass


def fail(message):
    raise LedgerError(message)


def today(args):
    return getattr(args, "date", None) or datetime.date.today().isoformat()


# ---------------------------------------------------------------- storage

def read_events(path):
    events = []
    if not path.exists():
        return events
    for number, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if not line.strip():
            continue
        try:
            events.append(json.loads(line))
        except json.JSONDecodeError as error:
            fail(f"{path.name} line {number} is not valid JSON: {error}")
    return events


def append_event(path, event):
    with path.open("a", encoding="utf-8") as handle:
        handle.write(json.dumps(event, ensure_ascii=False, sort_keys=True) + "\n")


def read_json_input(source):
    text = sys.stdin.read() if source == "-" else Path(source).read_text(encoding="utf-8")
    try:
        return json.loads(text)
    except json.JSONDecodeError as error:
        fail(f"input is not valid JSON: {error}")


def fold_runs():
    runs = {}
    for event in read_events(RUNS):
        if event.get("event") == "start":
            runs[event["id"]] = dict(event, ended=False, check_results=[], not_examined=[])
        elif event.get("event") == "end" and event.get("id") in runs:
            runs[event["id"]].update(
                ended=True,
                ended_at=event.get("at"),
                check_results=event.get("check_results", []),
                not_examined=event.get("not_examined", []),
                passes=event.get("passes", []),
            )
    return runs


def fold_findings():
    """Return {id: finding}. Each finding carries `state` and `history`."""
    findings = {}
    for event in read_events(FINDINGS):
        kind = event.get("event")
        if kind == "raise":
            finding = dict(event)
            finding["state"] = "open"
            finding["history"] = [{"to": "open", "at": event.get("at"), "run": event.get("run")}]
            findings[event["id"]] = finding
        elif kind == "state" and event.get("id") in findings:
            finding = findings[event["id"]]
            finding["state"] = event["to"]
            finding["history"].append({k: v for k, v in event.items() if k not in ("event", "id")})
    return findings


def next_id(prefix, existing):
    numbers = [int(i.split("-")[1]) for i in existing if i.startswith(prefix + "-")]
    return f"{prefix}-{(max(numbers) + 1 if numbers else 1):04d}"


# ---------------------------------------------------------------- paths

def anchor_path(anchor):
    """`src/loans/fees.py#late_fee` -> `src/loans/fees.py`."""
    return re.split(r"#| § ", anchor, maxsplit=1)[0].strip()


def path_matches(path, patterns):
    path = path.strip("/")
    for pattern in patterns:
        pattern = pattern.strip()
        if pattern in ("*", "**", "**/*"):
            return True
        clean = pattern.rstrip("/")
        if path == clean or path.startswith(clean + "/") or clean.startswith(path + "/"):
            return True
        if fnmatch.fnmatch(path, pattern):
            return True
    return False


def project_root():
    try:
        out = subprocess.run(
            ["git", "rev-parse", "--show-toplevel"], cwd=HERE,
            capture_output=True, text=True, check=True,
        )
        return Path(out.stdout.strip())
    except (OSError, subprocess.CalledProcessError):
        return Path.cwd()


# ---------------------------------------------------------------- checks.md

FIELD = re.compile(r"^([A-Z][A-Za-z -]*):\s*(.*)$")


def read_checks(path=CHECKS):
    """Return {class_key: {field: value-or-list}} from a checks file."""
    checks = {}
    if not path.exists():
        return checks
    key, field = None, None
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("### "):
            key, field = line[4:].strip(), None
            checks[key] = {}
            continue
        if key is None:
            continue
        if line.startswith("#"):
            key, field = None, None
            continue
        match = FIELD.match(line)
        if match:
            field = match.group(1).strip()
            checks[key][field] = match.group(2).strip()
        elif line.startswith("- ") and field:
            current = checks[key][field]
            items = current if isinstance(current, list) else ([current] if current else [])
            items.append(line[2:].strip())
            checks[key][field] = items
    return checks


def check_scope(check):
    scope = check.get("Scope", "*")
    items = scope if isinstance(scope, list) else re.split(r"[;,]\s*", scope)
    return [item for item in (i.strip().strip("`") for i in items) if item] or ["*"]


def set_check_status(key, status, note):
    """Change the Status line of a check, or append a skeleton block."""
    text = CHECKS.read_text(encoding="utf-8") if CHECKS.exists() else "# Checks\n"
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines) if l.strip() == f"### {key}"), None)
    if start is None:
        block = [
            "", f"### {key}", "",
            "Rule: TODO: when <condition>, check <what>.",
            "Root cause pattern: TODO",
            "How to look: TODO",
            "Scope: *",
            f"Status: {status}",
            f"Status note: {note}",
            "Confirmed by the user: no",
        ]
        CHECKS.write_text("\n".join(lines + block) + "\n", encoding="utf-8")
        return "added"
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("#")), len(lines))
    block = [l for l in lines[start + 1:end] if not l.startswith("Status note:")]
    while block and not block[-1].strip():
        block.pop()
    at = next((i for i, l in enumerate(block) if l.startswith("Status:")), None)
    if at is None:
        block += [f"Status: {status}", f"Status note: {note}"]
    else:
        block[at:at + 1] = [f"Status: {status}", f"Status note: {note}"]
    lines[start + 1:end] = block + ([""] if end < len(lines) else [])
    CHECKS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return "changed"


# ---------------------------------------------------------------- counters

def ever_confirmed(finding):
    return any(h.get("to") in ("confirmed", "fixed", "partly-fixed", "regressed")
               for h in finding["history"])


def counters(findings, runs):
    """Return {class_key: counter dict}."""
    result = {}
    run_order = list(runs)

    def entry(key):
        return result.setdefault(key, {
            "raised": 0, "confirmed": 0, "rejected": 0, "false_positive": 0,
            "missed": 0, "confirmed_runs": [], "clean_runs_since": 0, "open": 0,
            "last_hit": -1,
        })

    for finding in findings.values():
        counter = entry(finding["class"])
        counter["raised"] += 1
        if finding.get("kind") == "miss":
            counter["missed"] += 1
        if ever_confirmed(finding):
            counter["confirmed"] += 1
            if finding.get("run") and finding["run"] not in counter["confirmed_runs"]:
                counter["confirmed_runs"].append(finding["run"])
            hit = finding.get("run") or finding.get("after_run")
            if hit in run_order:
                counter["last_hit"] = max(counter["last_hit"], run_order.index(hit))
        if finding["state"] == "rejected":
            counter["rejected"] += 1
        if finding["state"] == "dismissed":
            last = finding["history"][-1]
            if last.get("reason") in ("false-positive", "not-applicable"):
                counter["false_positive"] += 1
        if finding["state"] in ACTIVE_STATES:
            counter["open"] += 1

    for key, counter in result.items():
        last_hit = counter.pop("last_hit")
        clean = 0
        for index, run_id in enumerate(run_order):
            if index <= last_hit:
                continue
            for check in runs[run_id].get("check_results", []):
                if check.get("class") == key and check.get("result") == "not-found":
                    clean += 1
        counter["clean_runs_since"] = clean
    return result


# ---------------------------------------------------------------- commands

def cmd_init(args):
    for path in (RUNS, FINDINGS):
        if not path.exists():
            path.write_text("", encoding="utf-8")
    if not CHECKS.exists():
        CHECKS.write_text(
            "# Checks\n\n"
            "One block per defect class. `ledger.py brief` reads the Rule, How to look,\n"
            "Scope and Status lines. Edit one block at a time; never rewrite the file.\n",
            encoding="utf-8",
        )
    print(f"ledger ready in {HERE}")


def cmd_run_start(args):
    runs = fold_runs()
    if args.kind not in RUN_KINDS:
        fail(f"--kind must be one of {', '.join(RUN_KINDS)}")
    if args.entry_evidence not in ENTRY_EVIDENCE:
        fail(f"--entry-evidence must be one of {', '.join(ENTRY_EVIDENCE)}")
    if not args.scope:
        fail("--scope needs at least one path: a run without a recorded scope "
             "cannot be told apart from a run that covered everything")
    run_id = next_id("R", runs)
    append_event(RUNS, {
        "event": "start", "id": run_id, "at": today(args), "kind": args.kind,
        "target": args.target, "commit": args.commit, "scope": args.scope,
        "out_of_scope": args.out_of_scope or [], "independent": args.independent == "yes",
        "entry_evidence": args.entry_evidence, "follows": args.follows,
    })
    print(run_id)


def cmd_run_end(args):
    runs = fold_runs()
    if args.run not in runs:
        fail(f"unknown run {args.run}")
    data = read_json_input(args.json) if args.json else {}
    results = data.get("check_results", [])
    for result in results:
        if result.get("result") not in CHECK_RESULTS:
            fail(f"check result for {result.get('class')} must be one of {', '.join(CHECK_RESULTS)}")
        if not result.get("searched"):
            fail(f"check result for {result.get('class')} needs `searched`: what was looked at")
    append_event(RUNS, {
        "event": "end", "id": args.run, "at": today(args), "check_results": results,
        "not_examined": data.get("not_examined", []), "passes": data.get("passes", []),
    })
    print(f"{args.run} ended; {len(results)} check results recorded")


def validate_raise(item, runs, findings, stored=False):
    missing = [f for f in RAISE_REQUIRED if not item.get(f)]
    if missing:
        fail(f"finding '{item.get('title', '?')}' lacks: {', '.join(missing)}")
    is_miss = item.get("kind") == "miss"
    if not is_miss and not item.get("run"):
        fail(f"finding '{item['title']}' lacks: run")
    if item.get("run") and item["run"] not in runs:
        fail(f"unknown run {item['run']}")
    if not CLASS_KEY.match(item["class"]):
        fail(f"class '{item['class']}' must be lower-case words joined by hyphens")
    if item["severity"] not in SEVERITIES:
        fail(f"severity must be one of {', '.join(SEVERITIES)}")
    evidence = item["evidence"]
    if not isinstance(evidence, list) or not evidence:
        fail("evidence must be a non-empty list")
    for piece in evidence:
        if not isinstance(piece, dict) or not piece.get("quote") or not piece.get("location"):
            fail("each evidence item needs `quote` (verbatim text) and `location`")
    if item.get("kind", "finding") not in ("finding", "miss"):
        fail("kind must be `finding` or `miss`")
    if is_miss and not item.get("found_how"):
        fail("a miss needs `found_how`: how the defect came to light outside a review")
    if is_miss and not stored and item.get("then", {}).get("to") != "confirmed":
        fail("a miss is a real defect: give `then` with `to: confirmed` and its evidence")
    if "then" in item:
        validate_change("open", item["then"], runs, findings)


def validate_change(current, change, runs, findings):
    target = change.get("to")
    if target not in TRANSITIONS:
        fail(f"unknown state '{target}'")
    if target not in TRANSITIONS[current]:
        fail(f"a finding in state '{current}' cannot move to '{target}'; "
             f"allowed: {', '.join(TRANSITIONS[current])}")
    needed = list(REQUIRED_ON_ENTRY.get(target, ()))
    needed += [f for f in REQUIRED_TO_LEAVE.get(current, ()) if f not in needed]
    missing = [f for f in needed if change.get(f) in (None, "", [])]
    if missing:
        fail(f"moving from '{current}' to '{target}' needs: {', '.join(missing)}")
    if target == "dismissed" and change["reason"] not in DISMISS_REASONS:
        fail(f"reason must be one of {', '.join(DISMISS_REASONS)}")
    for field in ("verified_in_run", "last_seen_run", "seen_in_run"):
        if change.get(field) and change[field] not in runs:
            fail(f"{field}: unknown run {change[field]}")
    if target == "duplicate" and change["duplicate_of"] not in findings:
        fail(f"duplicate_of: unknown finding {change['duplicate_of']}")


def cmd_raise(args):
    runs, findings = fold_runs(), fold_findings()
    data = read_json_input(args.json)
    items = data if isinstance(data, list) else [data]
    for item in items:
        validate_raise(item, runs, findings)
    for item in items:
        finding_id = next_id("F", findings)
        then = item.pop("then", None)
        path = anchor_path(item["anchor"])
        covering = [r for r, run in runs.items()
                    if run["ended"] and r != item.get("run") and path_matches(path, run["scope"])]
        event = dict(item, event="raise", id=finding_id, at=today(args),
                     run=item.get("run"), after_run=(list(runs)[-1] if runs else None),
                     kind=item.get("kind", "finding"),
                     pre_existing=bool(item.get("pre_existing", False)),
                     disclosed=bool(item.get("disclosed", False)))
        if event["kind"] == "miss":
            event["covered_by_runs"] = covering
        append_event(FINDINGS, event)
        findings[finding_id] = dict(event, state="open", history=[])
        line = f"{finding_id} raised ({event['kind']}, {event['class']})"
        if then:
            append_event(FINDINGS, dict(then, event="state", id=finding_id, at=today(args)))
            findings[finding_id]["state"] = then["to"]
            line += f" -> {then['to']}"
        print(line)
        if event["kind"] == "miss":
            if covering:
                outcome = set_check_status(
                    event["class"], "mandatory",
                    f"miss {finding_id} on {today(args)}; earlier runs covered it: {', '.join(covering)}")
                print(f"  check '{event['class']}' {outcome}: Status is now mandatory")
            else:
                print("  no ended run covered this path: recorded, but no review missed it")


def cmd_set(args):
    runs, findings = fold_runs(), fold_findings()
    if args.id not in findings:
        fail(f"unknown finding {args.id}")
    change = read_json_input(args.json)
    change["to"] = args.state
    validate_change(findings[args.id]["state"], change, runs, findings)
    append_event(FINDINGS, dict(change, event="state", id=args.id, at=today(args)))
    print(f"{args.id}: {findings[args.id]['state']} -> {args.state}")


def describe(finding):
    flags = [finding["severity"]]
    if finding.get("kind") == "miss":
        flags.append("miss")
    if finding.get("pre_existing"):
        flags.append("pre-existing")
    if finding.get("disclosed"):
        flags.append("disclosed by author")
    return (f"{finding['id']} [{finding['state']}] ({', '.join(flags)}) "
            f"{finding['anchor']} — {finding['title']} [{finding['class']}]")


def cmd_list(args):
    for finding in fold_findings().values():
        if args.state and finding["state"] not in args.state:
            continue
        if args.cls and finding["class"] != args.cls:
            continue
        if args.path and not path_matches(anchor_path(finding["anchor"]), args.path):
            continue
        print(describe(finding))


def cmd_show(args):
    findings = fold_findings()
    if args.id not in findings:
        fail(f"unknown finding {args.id}")
    print(json.dumps(findings[args.id], indent=2, ensure_ascii=False))


def closing_note(finding):
    last = finding["history"][-1]
    if finding["state"] == "rejected":
        return f"refuted: {last.get('refuting_evidence')}"
    if finding["state"] == "dismissed":
        return (f"dismissed as {last.get('reason')} by {last.get('by')}; "
                f"premise: {last.get('premise')}; recheck when: {last.get('recheck_when')}")
    if finding["state"] == "fixed":
        return f"fixed by {last.get('fix_ref')}, verified in {last.get('verified_in_run')}"
    if finding["state"] == "duplicate":
        return f"duplicate of {last.get('duplicate_of')}"
    return ""


def cmd_brief(args):
    runs, findings = fold_runs(), fold_findings()
    counts = counters(findings, runs)
    checks = read_checks()
    stores = [(Path(s), read_checks(Path(s))) for s in (args.store or [])]

    scope_paths = expand_paths(args.paths)
    wanted = []
    for origin, source in [("project", checks)] + [(str(p), c) for p, c in stores]:
        for key, check in source.items():
            status = check.get("Status", "candidate")
            if status not in ("mandatory", "active"):
                continue
            if origin == "project" or key not in checks:
                if path_matches_any(scope_paths, check_scope(check)):
                    wanted.append((origin, key, check, status))

    def rank(item):
        _, key, _, status = item
        counter = counts.get(key, {})
        return (0 if status == "mandatory" else 1, -counter.get("missed", 0),
                -counter.get("confirmed", 0))

    wanted.sort(key=rank)
    mandatory = [w for w in wanted if w[3] == "mandatory"]
    others = [w for w in wanted if w[3] != "mandatory"]
    room = max(args.limit - len(mandatory), 0)
    chosen, left_out = mandatory + others[:room], others[room:]

    print(f"# Review brief for: {', '.join(args.paths)}\n")
    print(f"## Checks to run ({len(chosen)})\n")
    if not chosen:
        print("No active check matches this scope.\n")
    for origin, key, check, status in chosen:
        counter = counts.get(key, {})
        print(f"- **{key}** [{status}; from {origin}] "
              f"(confirmed {counter.get('confirmed', 0)}, rejected {counter.get('rejected', 0)}, "
              f"missed {counter.get('missed', 0)})")
        for field in ("Rule", "How to look", "False-positive shapes", "Patterns that failed"):
            value = check.get(field)
            if value:
                text = "; ".join(value) if isinstance(value, list) else value
                print(f"  - {field}: {text}")
    if left_out:
        print(f"\nLeft out, over the limit of {args.limit}: "
              + ", ".join(key for _, key, _, _ in left_out))

    in_scope = [f for f in findings.values()
                if path_matches(anchor_path(f["anchor"]), args.paths)]
    print("\n## Findings already recorded in this scope\n")
    still_open = [f for f in in_scope if f["state"] in ACTIVE_STATES]
    closed = [f for f in in_scope if f["state"] in ("rejected", "dismissed", "duplicate")]
    fixed = [f for f in in_scope if f["state"] == "fixed"]
    if not in_scope:
        print("None.")
    for title, group in (("Still open: check whether each is still present", still_open),
                         ("Closed: do not raise again without new evidence", closed),
                         ("Fixed: a reappearance is a regression", fixed)):
        if group:
            print(f"{title}\n")
            for finding in group:
                note = closing_note(finding)
                print(f"- {describe(finding)}" + (f"\n  - {note}" if note else ""))
            print()

    history = {}
    for finding in in_scope:
        if ever_confirmed(finding):
            path = anchor_path(finding["anchor"])
            entry = history.setdefault(path, {"confirmed": 0, "missed": 0})
            entry["confirmed"] += 1
            entry["missed"] += 1 if finding.get("kind") == "miss" else 0
    print("## Files with confirmed findings before: read these in full\n")
    if not history:
        print("None.")
    for path, entry in sorted(history.items(), key=lambda kv: -kv[1]["confirmed"]):
        print(f"- {path} — confirmed {entry['confirmed']}, of which missed by a review {entry['missed']}")


def expand_paths(paths, limit=2000):
    """Add the files under each directory, so a glob such as `**/*.sql` can match."""
    root, result = project_root(), list(paths)
    for path in paths:
        directory = root / path
        if directory.is_dir():
            for index, item in enumerate(sorted(directory.rglob("*"))):
                if index >= limit:
                    break
                if item.is_file():
                    result.append(item.relative_to(root).as_posix())
    return result


def path_matches_any(paths, patterns):
    return any(path_matches(path, patterns) for path in paths)


def cmd_counters(args):
    counts = counters(fold_findings(), fold_runs())
    checks = read_checks()
    print("class | status | raised | confirmed | rejected | false positive | missed | clean runs since")
    print("---|---|---|---|---|---|---|---")
    for key in sorted(counts):
        c = counts[key]
        status = checks.get(key, {}).get("Status", "no check")
        print(f"{key} | {status} | {c['raised']} | {c['confirmed']} | {c['rejected']} | "
              f"{c['false_positive']} | {c['missed']} | {c['clean_runs_since']}")


def cmd_learn(args):
    counts = counters(fold_findings(), fold_runs())
    checks = read_checks()
    proposals = []
    for key in sorted(counts):
        c = counts[key]
        status = checks.get(key, {}).get("Status")
        if c["missed"] and status not in ("mandatory", "mechanized"):
            proposals.append((key, "set Status to mandatory",
                              f"missed by a review {c['missed']} time(s)"))
        if c["confirmed"] and status is None:
            proposals.append((key, "write a candidate check",
                              f"confirmed {c['confirmed']} time(s) and no check exists"))
        occurrences = len(c["confirmed_runs"]) + c["missed"]
        if occurrences >= args.mechanize_after and status != "mechanized":
            proposals.append((key, "propose a test, lint rule or type that removes the class",
                              f"confirmed in {len(c['confirmed_runs'])} run(s) "
                              f"({', '.join(c['confirmed_runs']) or 'none'}) and missed "
                              f"{c['missed']} time(s); if a check was already active when it "
                              "came back, do not reword the check"))
        noise = c["rejected"] + c["false_positive"]
        if noise >= args.retire_after and not c["confirmed"] and not c["missed"] \
                and status in ("candidate", "active"):
            proposals.append((key, "propose to retire the check",
                              f"raised {c['raised']}, never confirmed, {noise} rejected or false positive"))
        if status == "mandatory" and c["clean_runs_since"] >= args.relax_after:
            proposals.append((key, "propose to return the check to active",
                              f"{c['clean_runs_since']} runs in scope found nothing since the last hit"))
    if not proposals:
        print("No proposal. Thresholds: mechanize after "
              f"{args.mechanize_after} occurrences, retire after {args.retire_after}, "
              f"relax after {args.relax_after}.")
    for key, action, reason in proposals:
        print(f"- {key}: {action}. Reason: {reason}.")


def cmd_check_set(args):
    if args.status not in CHECK_STATUSES:
        fail(f"status must be one of {', '.join(CHECK_STATUSES)}")
    outcome = set_check_status(args.cls, args.status, f"{args.note} ({today(args)})")
    print(f"check '{args.cls}' {outcome}: Status is now {args.status}")


def cmd_stale(args):
    runs, findings = fold_runs(), fold_findings()
    root = project_root()
    order = list(runs)
    now = today(args)
    rows = []
    for finding in findings.values():
        last = finding["history"][-1]
        path = anchor_path(finding["anchor"])
        if finding["state"] in ACTIVE_STATES + ("dismissed",) and not (root / path).exists():
            rows.append(f"{finding['id']}: anchor file is gone ({path}); "
                        "decide between fixed, absent and a moved anchor")
        if finding["state"] == "dismissed":
            when = str(last.get("recheck_when", ""))
            if re.match(r"^\d{4}-\d{2}-\d{2}$", when):
                if when <= now:
                    rows.append(f"{finding['id']}: dismissal recheck date {when} has passed")
            else:
                rows.append(f"{finding['id']}: dismissal holds while: {last.get('premise')}; "
                            f"recheck when: {when} (check by hand)")
        if finding["state"] == "open" and finding.get("run") in order:
            later = len(order) - 1 - order.index(finding["run"])
            if later >= 2:
                rows.append(f"{finding['id']}: raised in {finding['run']} and still unverified "
                            f"after {later} later runs")
    print("\n".join(rows) if rows else "Nothing stale.")


def cmd_report(args):
    findings = fold_findings()
    print("# Findings that still need work\n")
    active = [f for f in findings.values() if f["state"] in ACTIVE_STATES]
    if not active:
        print("None.")
    for severity in SEVERITIES:
        group = [f for f in active if f["severity"] == severity]
        if group:
            print(f"## {severity}\n")
            for finding in group:
                print(f"- {describe(finding)}\n  - Root cause: {finding['root_cause']}"
                      f"\n  - Consequence: {finding['consequence']}")
            print()
    states = {}
    for finding in findings.values():
        states[finding["state"]] = states.get(finding["state"], 0) + 1
    print("Totals by state: " + (", ".join(f"{k} {v}" for k, v in sorted(states.items())) or "none"))


def cmd_check(args):
    """Validate the three files."""
    problems = []
    runs = fold_runs()
    findings, state = {}, {}
    for event in read_events(FINDINGS):
        try:
            if event.get("event") == "raise":
                validate_raise(event, runs, findings, stored=True)
                findings[event["id"]] = event
                state[event["id"]] = "open"
            elif event.get("event") == "state":
                validate_change(state[event["id"]], event, runs, findings)
                state[event["id"]] = event["to"]
        except (LedgerError, KeyError) as error:
            problems.append(f"{event.get('id', '?')}: {error}")
    checks = read_checks()
    for key, check in checks.items():
        if not CLASS_KEY.match(key):
            problems.append(f"checks.md: '{key}' is not a valid class key")
        if check.get("Status") not in CHECK_STATUSES:
            problems.append(f"checks.md: '{key}' has Status '{check.get('Status')}'")
        if check.get("Status") in ("active", "mandatory"):
            for field in ("Rule", "How to look"):
                if not check.get(field) or "TODO" in str(check.get(field)):
                    problems.append(f"checks.md: '{key}' is {check.get('Status')} but {field} is not written")
    for run_id, run in runs.items():
        if not run["ended"]:
            problems.append(f"{run_id}: started but never ended")
    print("\n".join(problems) if problems else "Ledger is consistent.")
    return 1 if problems else 0


# ---------------------------------------------------------------- main

def build_parser():
    parser = argparse.ArgumentParser(description="Review ledger tool")
    parser.add_argument("--date", help="ISO date to record instead of today")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("init", help="create empty ledger files").set_defaults(func=cmd_init)

    p = sub.add_parser("run-start", help="record that a review run starts; prints its id")
    p.add_argument("--kind", required=True, help="|".join(RUN_KINDS))
    p.add_argument("--target", required=True, help="what is reviewed, in a few words")
    p.add_argument("--commit", required=True, help="commit or version the run looked at")
    p.add_argument("--scope", nargs="+", help="paths or globs the run covers")
    p.add_argument("--out-of-scope", nargs="*", help="paths left out on purpose")
    p.add_argument("--independent", choices=("yes", "no"), required=True,
                   help="yes when the reviewer did not write the work")
    p.add_argument("--entry-evidence", required=True, help="|".join(ENTRY_EVIDENCE))
    p.add_argument("--follows", help="id of the run this one follows up")
    p.set_defaults(func=cmd_run_start)

    p = sub.add_parser("run-end", help="record check results and what was not examined")
    p.add_argument("run")
    p.add_argument("--json", help='{"check_results": [...], "not_examined": [...], "passes": [...]}')
    p.set_defaults(func=cmd_run_end)

    p = sub.add_parser("raise", help="record one finding or a list of findings")
    p.add_argument("--json", required=True)
    p.set_defaults(func=cmd_raise)

    p = sub.add_parser("set", help="change the state of a finding")
    p.add_argument("id")
    p.add_argument("state")
    p.add_argument("--json", required=True, help="fields the new state requires")
    p.set_defaults(func=cmd_set)

    p = sub.add_parser("list", help="list findings")
    p.add_argument("--state", nargs="*")
    p.add_argument("--class", dest="cls")
    p.add_argument("--path", nargs="*")
    p.set_defaults(func=cmd_list)

    p = sub.add_parser("show", help="print one finding with its history")
    p.add_argument("id")
    p.set_defaults(func=cmd_show)

    p = sub.add_parser("brief", help="what a review of these paths should know")
    p.add_argument("--paths", nargs="+", required=True)
    p.add_argument("--store", nargs="*", help="extra checks files, such as a user-level store")
    p.add_argument("--limit", type=int, default=12, help="most checks to list")
    p.set_defaults(func=cmd_brief)

    sub.add_parser("counters", help="counts per defect class").set_defaults(func=cmd_counters)

    p = sub.add_parser("learn", help="proposals from the counters")
    p.add_argument("--mechanize-after", type=int, default=2)
    p.add_argument("--retire-after", type=int, default=3)
    p.add_argument("--relax-after", type=int, default=5)
    p.set_defaults(func=cmd_learn)

    p = sub.add_parser("check-set", help="change the Status of a check in checks.md")
    p.add_argument("cls")
    p.add_argument("status")
    p.add_argument("--note", required=True, help="why, in a few words")
    p.set_defaults(func=cmd_check_set)

    sub.add_parser("stale", help="entries that need a second look").set_defaults(func=cmd_stale)
    sub.add_parser("report", help="findings that still need work").set_defaults(func=cmd_report)
    sub.add_parser("check", help="validate the ledger files").set_defaults(func=cmd_check)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        return args.func(args) or 0
    except LedgerError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
