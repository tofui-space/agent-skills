#!/usr/bin/env python3
"""Review ledger tool. Python 3 standard library only.

The ledger is three files in the directory that holds this script:

  runs.jsonl      one event per line: a review run starts or ends, learn ran
  findings.jsonl  one event per line: a finding is raised, changes state, or gets a note
  checks.md       one block per defect class: the check that later reviews run

Both .jsonl files are append-only. The current state of a run or a finding is
computed by reading its events in order. Counters are computed, never stored.

Run `python3 ledger.py <command> --help` for the arguments of a command.
JSON input is read from the file given with --json, or from standard input
when --json is "-". `--date YYYY-MM-DD` records that date instead of today;
it may stand before or after the command.
"""

import argparse
import datetime
import fnmatch
import json
import os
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
ENTRY_EVIDENCE = ("present", "absent", "failed", "unknown")
INDEPENDENT = {"yes": True, "no": False, "unknown": None}
CONTEXTS = ("separate", "one", "unknown")
CHECK_RESULTS = ("found", "not-found", "not-run")
CHECK_STATUSES = ("candidate", "active", "mandatory", "mechanized", "retired", "rejected")
DISMISS_REASONS = (
    "false-positive", "not-applicable", "accepted-risk", "wont-fix",
    "mitigated-elsewhere", "by-design", "known-issue",
)

# A finding in one of these states still needs work.
ACTIVE_STATES = ("open", "confirmed", "partly-fixed", "regressed")
# A finding in one of these states is settled and must not be raised again
# without new evidence.
CLOSED_STATES = ("rejected", "dismissed", "duplicate")

TRANSITIONS = {
    "open": ("confirmed", "rejected", "duplicate", "dismissed", "absent"),
    "confirmed": ("fixed", "partly-fixed", "dismissed", "duplicate", "absent"),
    "partly-fixed": ("fixed", "confirmed", "dismissed"),
    "fixed": ("regressed",),
    "regressed": ("fixed", "partly-fixed", "dismissed", "absent"),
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
    "regressed": ("reintroduced_by", "seen_in_run", "evidence",
                  "verified_by", "independent", "evidence_checked"),
}

# Extra fields for a change that reopens a closed finding, by source state.
REQUIRED_TO_LEAVE = {
    "rejected": ("new_evidence",),
    "dismissed": ("premise_change",),
    "duplicate": ("why",),
    "absent": ("seen_in_run",),
}

# Fields any state change may carry besides the required ones.
CHANGE_OPTIONAL = ("note", "run")
# Fields a regression may carry to describe the finding as it is now. They
# replace the values from the raise when the finding is read.
REGRESSION_OPTIONAL = ("severity", "trigger", "not_prevented_by", "searches", "fix_must")

RAISE_REQUIRED = (
    "class", "title", "anchor", "root_cause", "evidence",
    "consequence", "severity", "found_by",
)
RAISE_OPTIONAL = (
    "run", "kind", "found_how", "found_on", "introduced_by", "commit",
    "pre_existing", "disclosed", "trigger", "breaks", "not_prevented_by",
    "fix_must", "searches", "settle_by", "then",
)
NOTE_FIELDS = ("text", "run", "raised_again", "evidence")
RUN_END_FIELDS = ("check_results", "not_examined", "passes")

CLASS_KEY = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


class LedgerError(Exception):
    pass


def fail(message):
    raise LedgerError(message)


def today(args):
    return getattr(args, "date", None) or datetime.date.today().isoformat()


def reject_unknown(data, allowed, what):
    unknown = sorted(k for k in data if k not in allowed)
    if unknown:
        fail(f"{what} has fields this ledger does not know: {', '.join(unknown)}; "
             f"allowed: {', '.join(allowed)}")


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


DUPLICATE_HINT = ("two reviews wrote the ledger from the same base. Run `ledger.py check`, and "
                  "with the user's yes renumber the later review's run and findings by hand, as "
                  "the README's section \"Where the ledger is read and written\" describes")


def fold_runs(strict=True):
    runs = {}
    for event in read_events(RUNS):
        if event.get("event") == "start":
            if event["id"] in runs:
                if strict:
                    fail(f"run {event['id']} is started twice: {DUPLICATE_HINT}")
                continue  # `check` reports it; keep the first run as it was
            runs[event["id"]] = dict(event, ended=False, check_results=[],
                                     not_examined=[], passes=[])
        elif event.get("event") == "end" and event.get("id") in runs:
            runs[event["id"]].update(
                ended=True,
                ended_at=event.get("at"),
                check_results=event.get("check_results", []),
                not_examined=event.get("not_examined", []),
                passes=event.get("passes", []),
            )
    return runs


def learn_events():
    return [e for e in read_events(RUNS) if e.get("event") == "learn"]


def fold_findings():
    """Return {id: finding}. Each finding carries `state`, `history` and `notes`."""
    findings = {}
    for event in read_events(FINDINGS):
        kind = event.get("event")
        if kind == "raise" and event.get("id") in findings:
            fail(f"finding {event['id']} is raised twice: {DUPLICATE_HINT}")
        if kind == "raise":
            finding = dict(event)
            finding["state"] = "open"
            finding["history"] = [{"to": "open", "at": event.get("at"), "run": event.get("run")}]
            finding["notes"] = []
            findings[event["id"]] = finding
        elif kind == "state" and event.get("id") in findings:
            finding = findings[event["id"]]
            finding["state"] = event["to"]
            if event["to"] == "regressed":
                for field in REGRESSION_OPTIONAL + ("evidence",):
                    if field in event:
                        finding[field] = event[field]
            finding["history"].append({k: v for k, v in event.items() if k not in ("event", "id")})
        elif kind == "note" and event.get("id") in findings:
            findings[event["id"]]["notes"].append(
                {k: v for k, v in event.items() if k not in ("event", "id")})
    return findings


def next_id(prefix, existing):
    numbers = [int(i.split("-")[1]) for i in existing if i.startswith(prefix + "-")]
    return f"{prefix}-{(max(numbers) + 1 if numbers else 1):04d}"


# ---------------------------------------------------------------- git

def git(*arguments):
    """Run git in the ledger's directory; return (exit code, stdout)."""
    try:
        out = subprocess.run(["git", *arguments], cwd=HERE, capture_output=True, text=True)
        return out.returncode, out.stdout.strip()
    except OSError:
        return 128, ""


def commit_known(commit):
    return bool(commit) and git("cat-file", "-e", f"{commit}^{{commit}}")[0] == 0


def first_token(value):
    """`abc123 Add add-ons` -> `abc123`; the subject after a sha is for people."""
    parts = str(value or "").split()
    return parts[0] if parts else ""


def exists_at(commit, path):
    return git("cat-file", "-e", f"{commit}:{path}")[0] == 0


def contains_commit(later, earlier):
    """True or False when git can tell whether `later` contains `earlier`; None otherwise."""
    if not (commit_known(later) and commit_known(earlier)):
        return None
    return git("merge-base", "--is-ancestor", earlier, later)[0] == 0


def project_root():
    code, out = git("rev-parse", "--show-toplevel")
    return Path(out) if code == 0 and out else Path.cwd()


# ---------------------------------------------------------------- paths

def anchor_path(anchor):
    """`src/shop/cart.py#add_item` -> `src/shop/cart.py`."""
    return re.split(r"#| § ", anchor, maxsplit=1)[0].strip()


def location_path(location):
    """`src/a.py:12-14` or `docs/x.md § Goals` -> the path."""
    path = re.split(r" § ", location, maxsplit=1)[0].strip()
    return re.sub(r":\d+(-\d+)?$", "", path)


def finding_places(finding):
    """The anchor path and every path its evidence cites."""
    places = [anchor_path(finding["anchor"])]
    for piece in finding.get("evidence", []):
        path = location_path(str(piece.get("location", "")))
        if path and path not in places:
            places.append(path)
    return places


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


# ---------------------------------------------------------------- coverage

def covering_runs(finding, runs):
    """Ended runs, other than the one that raised it, that had the defect in scope.

    A run covers a defect when one of the defect's places (its anchor path or
    a path its evidence cites) was in the run's scope and not left out on
    purpose; the run started on or before the day the defect came to light;
    when the run's commit is known to git, that place existed at it; and, when
    both commits are known to git, the run's commit contains the commit that
    introduced the defect.

    Returns a list of (run id, remark).
    """
    places = finding_places(finding)
    found_on = finding.get("found_on") or finding.get("at") or "9999-12-31"
    introduced = first_token(finding.get("introduced_by"))
    result = []
    for run_id, run in runs.items():
        if not run["ended"] or run_id == finding.get("run"):
            continue
        if run.get("kind") == "follow-up" and not run.get("passes"):
            continue  # it verified fixes and was not asked to look for new defects
        in_scope = [p for p in places if path_matches(p, run.get("scope", []))
                    and not path_matches(p, run.get("out_of_scope", []))]
        if not in_scope:
            continue
        if str(run.get("at", "")) > found_on:
            continue
        if commit_known(run.get("commit")) and \
                not any(exists_at(run["commit"], p) for p in in_scope):
            continue
        remark = []
        if introduced:
            contains = contains_commit(run.get("commit"), introduced)
            if contains is False:
                continue
            if contains is None:
                remark.append("commits not comparable; covered by date and scope only")
        elif not commit_known(run.get("commit")):
            remark.append(f"commit {run.get('commit')} is not in this repository")
        result.append((run_id, "; ".join(remark)))
    return result


# ---------------------------------------------------------------- checks.md

FIELD = re.compile(r"^([A-Z][A-Za-z -]*):\s*(.*)$")


def named_stores(path=CHECKS):
    """Paths on `Store:` lines above the first block of checks.md."""
    found = []
    if not path.exists():
        return found
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.startswith("### "):
            break
        if line.startswith("Store:"):
            value = os.path.expanduser(line.split(":", 1)[1].strip())
            if value:
                found.append(value)
    return found


def raw_block(path, key):
    """The lines of one block of a checks file, without its heading, or None."""
    if not path.exists():
        return None
    lines = path.read_text(encoding="utf-8").splitlines()
    start = next((i for i, l in enumerate(lines) if l.strip() == f"### {key}"), None)
    if start is None:
        return None
    end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("#")), len(lines))
    block = [l for l in lines[start + 1:end]]
    while block and not block[0].strip():
        block.pop(0)
    while block and not block[-1].strip():
        block.pop()
    return block


def read_checks(path=CHECKS):
    """Return {class_key: {field: value-or-list}} from a checks file.

    A field written on several lines (such as `Status note:`) becomes a list.
    """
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
            field, value = match.group(1).strip(), match.group(2).strip()
            if field in checks[key]:
                current = checks[key][field]
                checks[key][field] = (current if isinstance(current, list) else [current]) + [value]
            else:
                checks[key][field] = value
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


def set_check_status(key, status, note, sources=None, note_if_unchanged=False):
    """Change the Status line of a check, or add its block.

    With no project block, or only a project `candidate`, a block for the same
    key in a store named on a `Store:` line is copied in; its `Sources` are
    replaced by `sources`, because they name findings of another project.
    Otherwise a skeleton block is added. Earlier `Status note:` lines are kept;
    the new one is added after them. With `note_if_unchanged`, a check that
    already has the status still gets the note, so the ledger shows the event.
    Returns (outcome, previous status).
    """
    text = CHECKS.read_text(encoding="utf-8") if CHECKS.exists() else "# Checks\n"
    lines = text.splitlines()
    start = next((i for i, l in enumerate(lines) if l.strip() == f"### {key}"), None)
    end = None
    previous = None
    if start is not None:
        end = next((i for i in range(start + 1, len(lines)) if lines[i].startswith("#")), len(lines))
        previous = next((l.split(":", 1)[1].strip() for l in lines[start + 1:end]
                         if l.startswith("Status:")), None)
    if start is None or previous == "candidate":
        for store in named_stores():
            copied = raw_block(Path(store), key)
            if copied:
                copied = [l for l in copied
                          if not l.startswith(("Status:", "Status note:", "Sources:"))]
                block = [f"### {key}", ""] + copied + (
                    [f"Sources: {sources}"] if sources else []) + [
                    f"Status: {status}", f"Status note: copied from {store}; {note}"]
                if start is None:
                    lines = lines + [""] + block
                else:
                    lines[start:end] = block + ([""] if end < len(lines) else [])
                CHECKS.write_text("\n".join(lines) + "\n", encoding="utf-8")
                return "copied from the store", previous
    if start is None:
        block = [
            "", f"### {key}", "",
            "Rule: TODO: when <condition>, check <what>.",
            "Root cause pattern: TODO",
            "How to look: TODO",
            "Scope: *",
        ] + ([f"Sources: {sources}"] if sources else []) + [
            f"Status: {status}",
            f"Status note: {note}",
            "Confirmed by the user: no",
        ]
        CHECKS.write_text("\n".join(lines + block) + "\n", encoding="utf-8")
        return "added", None
    block = lines[start + 1:end]
    while block and not block[-1].strip():
        block.pop()
    at = next((i for i, l in enumerate(block) if l.startswith("Status:")), None)
    previous = None
    if at is not None and block[at].split(":", 1)[1].strip() == status:
        if not note_if_unchanged:
            return "unchanged", status
        last_note = at
        for i in range(at + 1, len(block)):
            if block[i].startswith("Status note:"):
                last_note = i
            elif FIELD.match(block[i]) or not block[i].startswith("- "):
                break
        block.insert(last_note + 1, f"Status note: {note}")
        lines[start + 1:end] = block + ([""] if end < len(lines) else [])
        CHECKS.write_text("\n".join(lines) + "\n", encoding="utf-8")
        return "unchanged", status
    if at is None:
        block += [f"Status: {status}", f"Status note: {note}"]
    else:
        previous = block[at].split(":", 1)[1].strip()
        block[at] = f"Status: {status}"
        last_note = at
        for i in range(at + 1, len(block)):
            if block[i].startswith("Status note:"):
                last_note = i
            elif FIELD.match(block[i]) or not block[i].startswith("- "):
                break
        block.insert(last_note + 1, f"Status note: {note}")
    lines[start + 1:end] = block + ([""] if end < len(lines) else [])
    CHECKS.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return "changed", previous


# ---------------------------------------------------------------- counters

def ever_confirmed(finding):
    return any(h.get("to") in ("confirmed", "fixed", "partly-fixed", "regressed")
               for h in finding["history"])


def counters(findings, runs, checks=None):
    """Return {class_key: counter dict}, including classes that have only a check."""
    result = {}
    run_order = list(runs)

    def index(run_id):
        return run_order.index(run_id) if run_id in run_order else -1

    def entry(key):
        return result.setdefault(key, {
            "raised": 0, "confirmed": 0, "rejected": 0, "false_positive": 0,
            "missed": 0, "outside_scope": 0, "regressed": 0, "raised_again": 0,
            "confirmed_runs": [], "clean_runs_since": 0, "open": 0,
            "ids": {"confirmed": [], "missed": [], "outside_scope": [], "regressed": [],
                    "noise": []},
            "places": [], "last_hit": -1,
        })

    for key in (checks or {}):
        entry(key)

    for finding in findings.values():
        counter = entry(finding["class"])
        fid = finding["id"]
        counter["raised"] += 1
        if finding.get("kind") == "miss":
            if covering_runs(finding, runs):
                counter["missed"] += 1
                counter["ids"]["missed"].append(fid)
            else:
                counter["outside_scope"] += 1
                counter["ids"]["outside_scope"].append(fid)
            counter["last_hit"] = max(counter["last_hit"], index(finding.get("after_run")))
        if ever_confirmed(finding):
            counter["confirmed"] += 1
            counter["ids"]["confirmed"].append(fid)
            counter["places"].append((anchor_path(finding["anchor"]), fid))
            if finding.get("run") and finding["run"] not in counter["confirmed_runs"]:
                counter["confirmed_runs"].append(finding["run"])
            counter["last_hit"] = max(counter["last_hit"], index(finding.get("run")))
        for step in finding["history"]:
            if step.get("to") == "regressed":
                counter["regressed"] += 1
                if fid not in counter["ids"]["regressed"]:
                    counter["ids"]["regressed"].append(fid)
                counter["last_hit"] = max(counter["last_hit"], index(step.get("seen_in_run")))
        for note in finding["notes"]:
            if note.get("raised_again") and note.get("state_then") in CLOSED_STATES:
                counter["raised_again"] += 1
                if fid not in counter["ids"]["noise"]:
                    counter["ids"]["noise"].append(fid)
        if finding["state"] == "rejected":
            counter["rejected"] += 1
            if fid not in counter["ids"]["noise"]:
                counter["ids"]["noise"].append(fid)
        if finding["state"] == "dismissed":
            last = finding["history"][-1]
            if last.get("reason") in ("false-positive", "not-applicable"):
                counter["false_positive"] += 1
                if fid not in counter["ids"]["noise"]:
                    counter["ids"]["noise"].append(fid)
        if finding["state"] in ACTIVE_STATES:
            counter["open"] += 1

    for key, counter in result.items():
        last_hit = counter.pop("last_hit")
        clean = 0
        for position, run_id in enumerate(run_order):
            if position <= last_hit:
                continue
            for check in runs[run_id].get("check_results", []):
                if check.get("class") == key and check.get("result") == "not-found":
                    clean += 1
        counter["clean_runs_since"] = clean
        counter["occurrences"] = (len(counter["confirmed_runs"]) + counter["missed"]
                                  + counter["outside_scope"] + counter["regressed"])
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
        "out_of_scope": args.out_of_scope or [], "independent": INDEPENDENT[args.independent],
        "contexts": args.contexts, "entry_evidence": args.entry_evidence,
        "follows": args.follows,
    })
    print(run_id)
    if not commit_known(args.commit):
        print(f"  note: {args.commit} is not a commit in this repository; "
              "a later miss can be compared with this run by date and scope only")


def mandatory_checks_for(run):
    scope = expand_paths(run.get("scope", []))
    return [key for key, check in read_checks().items()
            if check.get("Status") == "mandatory" and path_matches_any(scope, check_scope(check))]


def cmd_run_end(args):
    runs = fold_runs()
    if args.run not in runs:
        fail(f"unknown run {args.run}")
    if runs[args.run]["ended"]:
        fail(f"{args.run} has already ended")
    data = read_json_input(args.json) if args.json else {}
    reject_unknown(data, RUN_END_FIELDS, "run-end input")
    results = data.get("check_results", [])
    for result in results:
        reject_unknown(result, ("class", "result", "searched", "reason"), "a check result")
        if result.get("result") not in CHECK_RESULTS:
            fail(f"check result for {result.get('class')} must be one of {', '.join(CHECK_RESULTS)}")
        if result["result"] == "not-run":
            if not result.get("reason"):
                fail(f"check result for {result.get('class')} is not-run and needs `reason`: "
                     "why it was not run")
        elif not result.get("searched"):
            fail(f"check result for {result.get('class')} needs `searched`: what was looked at")
    reported = {r.get("class") for r in results}
    missing = [k for k in mandatory_checks_for(runs[args.run]) if k not in reported]
    if missing:
        fail(f"mandatory check(s) in this run's scope have no result: {', '.join(missing)}; "
             "give found or not-found with `searched`, or not-run with `reason`")
    for field in ("not_examined", "passes"):
        value = data.get(field, [])
        if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
            fail(f"`{field}` must be a list of strings")
    append_event(RUNS, {
        "event": "end", "id": args.run, "at": today(args), "check_results": results,
        "not_examined": data.get("not_examined", []), "passes": data.get("passes", []),
    })
    print(f"{args.run} ended; {len(results)} check results recorded")


def validate_evidence(evidence, what="evidence"):
    if not isinstance(evidence, list) or not evidence:
        fail(f"{what} must be a non-empty list")
    for piece in evidence:
        if not isinstance(piece, dict) or not piece.get("quote") or not piece.get("location"):
            fail(f"each {what} item needs `quote` (verbatim text) and `location`")


def validate_raise(item, runs, findings, stored=False):
    if not stored:
        reject_unknown(item, RAISE_REQUIRED + RAISE_OPTIONAL, f"finding '{item.get('title', '?')}'")
    if "then" in item and not isinstance(item["then"], dict):
        fail('`then` must be an object, for example {"to": "confirmed", "verified_by": ..., '
             '"independent": ..., "evidence_checked": ...}')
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
    found_by = item["found_by"]
    if not (isinstance(found_by, str) or (isinstance(found_by, list) and found_by
                                          and all(isinstance(f, str) for f in found_by))):
        fail("found_by must be a string or a list of strings")
    validate_evidence(item["evidence"])
    if item.get("kind", "finding") not in ("finding", "miss"):
        fail("kind must be `finding` or `miss`")
    if is_miss and not item.get("found_how"):
        fail("a miss needs `found_how`: how the defect came to light outside a review")
    if item.get("found_on") and not DATE.match(str(item["found_on"])):
        fail("found_on must be a date, YYYY-MM-DD")
    searches = item.get("searches")
    if searches is not None and (not isinstance(searches, list)
                                 or not all(isinstance(s, str) for s in searches)):
        fail("searches must be a list of strings")
    if is_miss and not stored and item.get("then", {}).get("to") != "confirmed":
        fail("a miss is a real defect: give `then` with `to: confirmed` and its evidence")
    if "then" in item:
        validate_change("open", item["then"], runs, findings, stored=stored)


def validate_change(current, change, runs, findings, stored=False):
    target = change.get("to")
    if target not in TRANSITIONS:
        fail(f"unknown state '{target}'")
    if target not in TRANSITIONS[current]:
        fail(f"a finding in state '{current}' cannot move to '{target}'; "
             f"allowed: {', '.join(TRANSITIONS[current])}")
    needed = list(REQUIRED_ON_ENTRY.get(target, ()))
    needed += [f for f in REQUIRED_TO_LEAVE.get(current, ()) if f not in needed]
    if not stored:
        optional = list(CHANGE_OPTIONAL) + (list(REGRESSION_OPTIONAL) if target == "regressed" else [])
        reject_unknown(change, ["to"] + needed + optional,
                       f"a change from '{current}' to '{target}'")
    missing = [f for f in needed if change.get(f) in (None, "", [])]
    if missing:
        fail(f"moving from '{current}' to '{target}' needs: {', '.join(missing)}")
    if "independent" in needed and not isinstance(change["independent"], bool):
        fail("independent must be true or false")
    if target == "dismissed" and change["reason"] not in DISMISS_REASONS:
        fail(f"reason must be one of {', '.join(DISMISS_REASONS)}")
    if target == "regressed":
        validate_evidence(change["evidence"])
        if change.get("severity") and change["severity"] not in SEVERITIES:
            fail(f"severity must be one of {', '.join(SEVERITIES)}")
    for field in ("verified_in_run", "last_seen_run", "seen_in_run", "run"):
        if change.get(field) and change[field] not in runs:
            fail(f"{field}: unknown run {change[field]}")
    if target == "duplicate" and change["duplicate_of"] not in findings:
        fail(f"duplicate_of: unknown finding {change['duplicate_of']}")


def describe_run(run_id, run, remark=""):
    passes = ", ".join(run.get("passes") or []) or "none recorded"
    line = f"{run_id} {run.get('at')} at {run.get('commit')}; passes: {passes}"
    return line + (f" ({remark})" if remark else "")


def cmd_raise(args):
    runs, findings = fold_runs(), fold_findings()
    data = read_json_input(args.json)
    items = data if isinstance(data, list) else [data]
    for item in items:
        validate_raise(item, runs, findings)
    for item in items:
        finding_id = next_id("F", findings)
        then = item.pop("then", None)
        event = dict(item, event="raise", id=finding_id, at=today(args),
                     run=item.get("run"), after_run=(list(runs)[-1] if runs else None),
                     kind=item.get("kind", "finding"))
        covering = covering_runs(event, runs) if event["kind"] == "miss" else []
        remarks = []
        if event["kind"] == "miss":
            event["covered_by_runs"] = [run_id for run_id, _ in covering]
            if event.get("introduced_by") and not commit_known(first_token(event["introduced_by"])):
                remarks.append(f"  note: introduced_by '{first_token(event['introduced_by'])}' is not a "
                               "commit in this repository; coverage was judged by date and scope only")
        append_event(FINDINGS, event)
        findings[finding_id] = dict(event, state="open", history=[], notes=[])
        line = f"{finding_id} raised ({event['kind']}, {event['class']})"
        if then:
            append_event(FINDINGS, dict(then, event="state", id=finding_id, at=today(args)))
            findings[finding_id]["state"] = then["to"]
            line += f" -> {then['to']}"
        print("\n".join([line] + remarks))
        if event["kind"] != "miss":
            continue
        places = ", ".join(finding_places(event))
        if covering:
            print(f"  earlier runs had one of these places in scope ({places}):")
            for run_id, remark in covering:
                print(f"  - {describe_run(run_id, runs[run_id], remark)}")
            outcome, previous = set_check_status(
                event["class"], "mandatory",
                f"miss {finding_id}, came to light {event.get('found_on') or today(args)}; "
                f"earlier runs covered it: {', '.join(r for r, _ in covering)}",
                sources=finding_id, note_if_unchanged=True)
            if outcome == "unchanged":
                print(f"  check '{event['class']}' was already mandatory; "
                      "only a Status note naming the miss was added")
            else:
                was = f" (was {previous})" if previous else ""
                print(f"  check '{event['class']}' {outcome}: Status is now mandatory{was}")
        else:
            print(f"  no ended run that looked for new defects had {places} in scope before "
                  f"{event.get('found_on') or event['at']} (a follow-up run with no recorded "
                  "passes only verified fixes): no review missed it")


def cmd_set(args):
    runs, findings = fold_runs(), fold_findings()
    if args.id not in findings:
        fail(f"unknown finding {args.id}")
    change = read_json_input(args.json)
    change["to"] = args.state
    validate_change(findings[args.id]["state"], change, runs, findings)
    append_event(FINDINGS, dict(change, event="state", id=args.id, at=today(args)))
    print(f"{args.id}: {findings[args.id]['state']} -> {args.state}")


def cmd_note(args):
    runs, findings = fold_runs(), fold_findings()
    if args.id not in findings:
        fail(f"unknown finding {args.id}")
    note = read_json_input(args.json)
    reject_unknown(note, NOTE_FIELDS, "a note")
    if not note.get("text"):
        fail("a note needs `text`")
    if note.get("run") and note["run"] not in runs:
        fail(f"run: unknown run {note['run']}")
    if "raised_again" in note and not isinstance(note["raised_again"], bool):
        fail("raised_again must be true or false")
    if note.get("raised_again") and not note.get("run"):
        fail("raised_again needs `run`: the run that raised it again")
    if "evidence" in note:
        validate_evidence(note["evidence"])
    state = findings[args.id]["state"]
    append_event(FINDINGS, dict(note, event="note", id=args.id, at=today(args), state_then=state))
    print(f"{args.id} [{state}]: note recorded" + (" (raised again)" if note.get("raised_again") else ""))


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
        if args.path and not any(path_matches(p, args.path) for p in finding_places(finding)):
            continue
        print(describe(finding))


def cmd_show(args):
    findings = fold_findings()
    if args.id not in findings:
        fail(f"unknown finding {args.id}")
    print(json.dumps(findings[args.id], indent=2, ensure_ascii=False))


def last_verification(finding):
    for step in reversed(finding["history"]):
        if step.get("verified_by"):
            return step
    return None


def cmd_block(args):
    """Print findings as report blocks."""
    findings = fold_findings()
    for number, fid in enumerate(args.ids):
        if fid not in findings:
            fail(f"unknown finding {fid}")
        f = findings[fid]
        design = " § " in f["anchor"]
        title = f["title"]
        if f["state"] == "regressed":
            title += " (regression of a fixed finding)"
        lines = [f"### {fid} · {f['severity']} · {title}", ""]
        lines.append(f"- **Root cause:** {f['root_cause']}")
        current = [s for s in f["history"] if s.get("to") == "regressed"]
        for piece in f["evidence"]:
            lines.append(f"- **Evidence:** `{piece['quote']}` ({piece['location']})")
        if f.get("trigger"):
            lines.append(f"- **{'Condition' if design else 'Trigger'}:** {f['trigger']}")
        if f.get("breaks"):
            lines.append(f"- **Breaks:** {f['breaks']}")
        lines.append(f"- **Consequence:** {f['consequence']}")
        if f.get("not_prevented_by"):
            lines.append(f"- **Not prevented by:** {f['not_prevented_by']}")
        if current:
            lines.append(f"- **Reintroduced by:** {current[-1]['reintroduced_by']}")
        step = last_verification(f)
        if step:
            who = "independent" if step.get("independent") else "not independent"
            text = step.get("evidence_checked") or step.get("refuting_evidence")
            lines.append(f"- **Verified:** {text} ({step['verified_by']}; {who})")
        elif f["state"] == "open":
            lines.append("- **Verified:** not yet; unresolved"
                         + (f". What would settle it: {f['settle_by']}" if f.get("settle_by") else ""))
        if f.get("searches"):
            lines.append("- **Siblings searched:** " + "; ".join(f["searches"]))
        if f.get("fix_must"):
            lines.append(f"- **A fix must:** {f['fix_must']}")
        lines.append(f"- **Class:** {f['class']}")
        print("\n".join(lines) + ("\n" if number < len(args.ids) - 1 else ""))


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
    checks = read_checks()
    counts = counters(findings, runs, checks)
    store_paths = list(args.store or []) + named_stores()
    stores = [(Path(s), read_checks(Path(s))) for s in dict.fromkeys(store_paths)]
    for store, _ in stores:
        if not store.exists():
            print(f"note: store {store} not found; its classes are not in this brief", file=sys.stderr)

    scope_paths = expand_paths(args.paths)
    wanted = []
    for origin, source in [("project", checks)] + [(str(p), c) for p, c in stores]:
        for key, check in source.items():
            status = check.get("Status", "candidate")
            if status not in ("mandatory", "active"):
                continue
            if origin == "project" or key not in checks \
                    or checks[key].get("Status", "candidate") == "candidate":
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
              f"missed {counter.get('missed', 0)}, regressed {counter.get('regressed', 0)})")
        for field in ("Rule", "How to look", "False-positive shapes", "Patterns that failed"):
            value = check.get(field)
            if not value:
                continue
            if isinstance(value, list):
                print(f"  - {field}:")
                for item in value:
                    print(f"    - {item}")
            else:
                print(f"  - {field}: {value}")
    if left_out:
        print(f"\nLeft out, over the limit of {args.limit}: "
              + ", ".join(key for _, key, _, _ in left_out))

    in_scope = [f for f in findings.values()
                if path_matches_any(finding_places(f), args.paths)]
    print("\n## Findings already recorded in this scope\n")
    still_open = [f for f in in_scope if f["state"] in ACTIVE_STATES]
    closed = [f for f in in_scope if f["state"] in CLOSED_STATES]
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
                again = sum(1 for n in finding["notes"] if n.get("raised_again"))
                if again:
                    note += f"{'; ' if note else ''}raised again {again} time(s) since"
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
        print(f"- {path} — confirmed {entry['confirmed']}, "
              f"of which found outside a review {entry['missed']}")


def checks_with_stores():
    """The project's checks, plus store blocks for keys the project lacks or has only as a candidate."""
    checks = read_checks()
    for store in named_stores():
        for key, check in read_checks(Path(store)).items():
            if key not in checks or checks[key].get("Status", "candidate") == "candidate":
                checks[key] = dict(check, Store=store)
    return checks


def cmd_counters(args):
    checks = checks_with_stores()
    counts = counters(fold_findings(), fold_runs(), checks)
    print("class | status | raised | confirmed | rejected | false positive | raised again "
          "| missed | outside scope | regressed | clean runs since")
    print("---|---|---|---|---|---|---|---|---|---|---")
    for key in sorted(counts):
        c = counts[key]
        status = checks.get(key, {}).get("Status", "no check")
        if checks.get(key, {}).get("Store"):
            status += " (in the store)"
        print(f"{key} | {status} | {c['raised']} | {c['confirmed']} | {c['rejected']} | "
              f"{c['false_positive']} | {c['raised_again']} | {c['missed']} | "
              f"{c['outside_scope']} | {c['regressed']} | {c['clean_runs_since']}")


def ids(items):
    return ", ".join(items) or "none"


def cmd_learn(args):
    runs = fold_runs()
    checks = checks_with_stores()
    counts = counters(fold_findings(), runs, checks)
    ended = [r for r, run in runs.items() if run["ended"]]
    previous = learn_events()
    if previous:
        last = previous[-1]
        since = ended[ended.index(last["after_run"]) + 1:] if last.get("after_run") in ended else ended
        print(f"Last learn: {last['at']}, after {last.get('after_run') or 'no run'}. "
              f"Ended runs since: {len(since)}.\n")
    else:
        print(f"No earlier learn recorded. Ended runs: {len(ended)}.\n")

    proposals = []
    for key in sorted(counts):
        c = counts[key]
        check = checks.get(key)
        status = check.get("Status") if check else None
        hits = c["ids"]["confirmed"]
        notes = check.get("Status note", []) if check else []
        notes = " ".join(notes if isinstance(notes, list) else [notes])
        # A miss already named in a Status note was applied; a status changed since is a decision.
        unapplied = [m for m in c["ids"]["missed"] if not re.search(rf"\b{m}\b", notes)]
        if unapplied and status not in ("mandatory", "mechanized"):
            where = f" (in the store {check['Store']}: copy it into checks.md first)" \
                if check and check.get("Store") else ""
            proposals.append((key, f"set Status to mandatory{where}, naming {ids(unapplied)} in --note",
                              f"missed in a covered place: {ids(unapplied)}"))
        if c["outside_scope"]:
            proposals.append((key, "ask why these places were in no review's scope",
                              f"found outside every review's scope: {ids(c['ids']['outside_scope'])}"))
        if c["confirmed"] and status is None:
            scope = "; ".join(sorted({str(Path(p).parent) + "/" for p, _ in c["places"]}))
            proposals.append((key, f"write a candidate check scoped to {scope}",
                              f"confirmed and no check exists: {ids(hits)}"))
        if status == "candidate" and c["occurrences"] >= 2:
            proposals.append((key, "promote the check from candidate to active",
                              f"{c['occurrences']} separate occurrences: {ids(hits)}"))
        if check and status in ("candidate", "active", "mandatory"):
            outside = [(p, f) for p, f in c["places"] if not path_matches(p, check_scope(check))]
            if outside:
                proposals.append((key, f"widen Scope to include {'; '.join(sorted({p for p, _ in outside}))}",
                                  f"confirmed outside the check's scope: {ids([f for _, f in outside])}"))
        if c["occurrences"] >= args.mechanize_after and status != "mechanized":
            came_back = c["missed"] + c["regressed"]
            proposals.append((
                key, "propose a type, test or lint rule that removes the class; "
                     "first look for one that exists but does not gate",
                f"{c['occurrences']} occurrences: confirmed in {len(c['confirmed_runs'])} run(s) "
                f"({ids(c['confirmed_runs'])}), missed {c['missed'] + c['outside_scope']} "
                f"({ids(c['ids']['missed'] + c['ids']['outside_scope'])}), regressed {c['regressed']} "
                f"({ids(c['ids']['regressed'])})"
                + ("; it came back while a check existed, so do not reword the check"
                   if came_back and check else "")))
        noise = c["rejected"] + c["false_positive"] + c["raised_again"]
        if check and c["confirmed"] and noise >= args.narrow_after \
                and status in ("candidate", "active", "mandatory"):
            proposals.append((key, "add a false-positive shape taken from the refuting evidence",
                              f"{noise} rejected, false positive or raised again after closing: "
                              f"{ids(c['ids']['noise'])}"))
        if noise >= args.retire_after and not c["confirmed"] and not c["missed"] \
                and status in ("candidate", "active"):
            proposals.append((key, "propose to retire the check",
                              f"raised {c['raised']}, never confirmed; {noise} rejected, "
                              f"false positive or raised again: {ids(c['ids']['noise'])}"))
        if status == "mandatory" and c["clean_runs_since"] >= args.relax_after:
            proposals.append((key, "propose to return the check to active",
                              f"{c['clean_runs_since']} runs in scope found nothing since the last hit"))
    if not proposals:
        print("No proposal. Thresholds: mechanize after "
              f"{args.mechanize_after} occurrences, add a false-positive shape after "
              f"{args.narrow_after}, retire after {args.retire_after}, relax after {args.relax_after}.")
    for key, action, reason in proposals:
        print(f"- {key}: {action}. Evidence: {reason}.")
    if args.dry_run:
        print("\n(dry run: not recorded as a learn session)")
    else:
        append_event(RUNS, {"event": "learn", "at": today(args),
                            "after_run": ended[-1] if ended else None,
                            "proposals": len(proposals)})


def cmd_check_set(args):
    if args.status not in CHECK_STATUSES:
        fail(f"status must be one of {', '.join(CHECK_STATUSES)}")
    outcome, previous = set_check_status(args.cls, args.status, f"{args.note} ({today(args)})")
    if outcome == "unchanged":
        print(f"check '{args.cls}' is already {args.status}; nothing changed")
        return
    was = f" (was {previous})" if previous else ""
    print(f"check '{args.cls}' {outcome}: Status is now {args.status}{was}")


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
            if DATE.match(when):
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
    problems, remarks = [], []
    runs = fold_runs(strict=False)
    findings, state, duplicates = {}, {}, set()
    for event in read_events(FINDINGS):
        if event.get("id") in duplicates and event.get("event") != "raise":
            continue  # its events cannot be told apart until the duplicate is renumbered
        try:
            if event.get("event") == "raise":
                if event["id"] in findings:
                    duplicates.add(event["id"])
                    fail(f"raised twice ({findings[event['id']].get('title')!r} and "
                         f"{event.get('title')!r}): two reviews wrote the ledger from the same "
                         "base; renumber the later one by hand")
                validate_raise(event, runs, findings, stored=True)
                findings[event["id"]] = event
                state[event["id"]] = "open"
            elif event.get("event") == "state":
                validate_change(state[event["id"]], event, runs, findings, stored=True)
                state[event["id"]] = event["to"]
            elif event.get("event") == "note":
                if event["id"] not in findings:
                    fail(f"note for unknown finding {event['id']}")
                if event.get("run") and event["run"] not in runs:
                    fail(f"note names unknown run {event['run']}")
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
        if check.get("Status") == "mechanized":
            mech = str(check.get("Mechanical check", "")).strip()
            if not mech or mech.lower() == "none":
                problems.append(f"checks.md: '{key}' is mechanized but names no Mechanical check")
    started = [e["id"] for e in read_events(RUNS) if e.get("event") == "start"]
    for run_id in sorted({r for r in started if started.count(r) > 1}):
        problems.append(f"{run_id}: started twice: two reviews wrote the ledger from the same base; "
                        "renumber the later one by hand")
    for run_id, run in runs.items():
        if not run["ended"]:
            problems.append(f"{run_id}: started but never ended")
        if run.get("commit") and not commit_known(run["commit"]):
            remarks.append(f"{run_id}: commit {run['commit']} is not in this repository")
    print("\n".join(problems) if problems else "Ledger is consistent.")
    if remarks:
        print("\nRemarks, not errors:\n" + "\n".join(f"- {r}" for r in remarks))
    return 1 if problems else 0


# ---------------------------------------------------------------- main

def iso_date(value):
    if not DATE.match(value):
        raise argparse.ArgumentTypeError("use YYYY-MM-DD")
    return value


def build_parser():
    common = argparse.ArgumentParser(add_help=False)
    common.add_argument("--date", type=iso_date, default=argparse.SUPPRESS,
                        help="record this date (YYYY-MM-DD) instead of today")
    parser = argparse.ArgumentParser(description="Review ledger tool", parents=[common])
    sub = parser.add_subparsers(dest="command", required=True)

    def command(name, help_text):
        return sub.add_parser(name, help=help_text, parents=[common])

    command("init", "create empty ledger files").set_defaults(func=cmd_init)

    p = command("run-start", "record that a review run starts; prints its id")
    p.add_argument("--kind", required=True, help="|".join(RUN_KINDS))
    p.add_argument("--target", required=True, help="what is reviewed, in a few words")
    p.add_argument("--commit", required=True,
                   help="commit the run looked at; for a document, its version")
    p.add_argument("--scope", nargs="+", help="paths or globs the run covers")
    p.add_argument("--out-of-scope", nargs="*", help="paths left out on purpose")
    p.add_argument("--independent", choices=tuple(INDEPENDENT), required=True,
                   help="yes when the reviewer wrote none of the work; "
                        "unknown when an imported review does not say")
    p.add_argument("--contexts", choices=CONTEXTS, default="unknown",
                   help="whether the passes and the refutation ran in separate contexts")
    p.add_argument("--entry-evidence", required=True,
                   help="|".join(ENTRY_EVIDENCE) + "; see the README")
    p.add_argument("--follows", help="id of the run this one follows up")
    p.set_defaults(func=cmd_run_start)

    p = command("run-end", "record check results, passes and what was not examined")
    p.add_argument("run")
    p.add_argument("--json", help='{"check_results": [...], "not_examined": [...], "passes": [...]}')
    p.set_defaults(func=cmd_run_end)

    p = command("raise", "record one finding or a list of findings")
    p.add_argument("--json", required=True)
    p.set_defaults(func=cmd_raise)

    p = command("set", "change the state of a finding")
    p.add_argument("id")
    p.add_argument("state")
    p.add_argument("--json", required=True, help="fields the new state requires")
    p.set_defaults(func=cmd_set)

    p = command("note", "add a note to a finding without changing its state")
    p.add_argument("id")
    p.add_argument("--json", required=True,
                   help='{"text": ..., "run": ..., "raised_again": true|false, "evidence": [...]}')
    p.set_defaults(func=cmd_note)

    p = command("list", "list findings")
    p.add_argument("--state", nargs="*")
    p.add_argument("--class", dest="cls")
    p.add_argument("--path", nargs="*", help="findings whose anchor or evidence is under these paths")
    p.set_defaults(func=cmd_list)

    p = command("show", "print one finding with its history and notes")
    p.add_argument("id")
    p.set_defaults(func=cmd_show)

    p = command("block", "print findings as report blocks")
    p.add_argument("ids", nargs="+")
    p.set_defaults(func=cmd_block)

    p = command("brief", "what a review of these paths should know")
    p.add_argument("--paths", nargs="+", required=True)
    p.add_argument("--store", nargs="*", help="extra checks files, such as a user-level store")
    p.add_argument("--limit", type=int, default=12, help="most checks to list")
    p.set_defaults(func=cmd_brief)

    command("counters", "counts per defect class").set_defaults(func=cmd_counters)

    p = command("learn", "proposals from the counters; records that learn ran")
    p.add_argument("--mechanize-after", type=int, default=2)
    p.add_argument("--narrow-after", type=int, default=2)
    p.add_argument("--retire-after", type=int, default=3)
    p.add_argument("--relax-after", type=int, default=5)
    p.add_argument("--dry-run", action="store_true", help="print, but do not record a learn session")
    p.set_defaults(func=cmd_learn)

    p = command("check-set", "change the Status of a check in checks.md")
    p.add_argument("cls")
    p.add_argument("status")
    p.add_argument("--note", required=True, help="why, in a few words")
    p.set_defaults(func=cmd_check_set)

    command("stale", "entries that need a second look").set_defaults(func=cmd_stale)
    command("report", "findings that still need work").set_defaults(func=cmd_report)
    command("check", "validate the ledger files").set_defaults(func=cmd_check)
    return parser


def refuse_duplicates():
    """Stop on an identifier used twice, as two reviews from one base leave it."""
    seen = {}
    for path, kind in ((RUNS, "start"), (FINDINGS, "raise")):
        for event in read_events(path):
            if event.get("event") == kind:
                if event.get("id") in seen:
                    what = "run" if kind == "start" else "finding"
                    fail(f"{what} {event['id']} is {'started' if kind == 'start' else 'raised'} "
                         f"twice: {DUPLICATE_HINT}")
                seen[event.get("id")] = True


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command not in ("init", "check"):
            refuse_duplicates()
        return args.func(args) or 0
    except LedgerError as error:
        print(f"error: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
