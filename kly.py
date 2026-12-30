"""Klÿ() 4.0 | optional local reader. Standard library only. Python 3.10+."""
from __future__ import annotations
import argparse
import datetime as dt
import hashlib
import os
from pathlib import Path, PureWindowsPath
import re
import sys
from graphlib import CycleError, TopologicalSorter

BASE = Path(__file__).resolve().parent
NAME = r"[A-Z][A-Z0-9]{1,11}"
STATES = {
    "D": {"proposed", "ratified", "declined"},
    "T": {"backlog", "ready", "active", "verification", "blocked", "complete", "cancelled"},
    "B": {"observed", "reported"},
}
FILES = {"D": "DECISIONS.md", "T": "BACKLOG.md", "B": "BUILDS.md"}
REQUIRED = {
    "S": "Project Updated Goal Scope Protect Focus Target Watch Decisions Evidence Unknown Next Owner Stop",
    "D": "Date Decision Scope Why Source Supersedes",
    "T": "Title Why Accept Needs",
    "B": "Date File SHA256 Parents Basis Result Limits",
}

def require(ok, message):
    if not ok:
        raise ValueError(message)

def plain(path):
    require(path.is_file() and not path.is_symlink() and path.stat().st_size <= 2_000_000,
            f"Expected a regular, local text file of at most 2 MB at {path.name}")
    return path.read_text(encoding="utf-8-sig")

def identify(path):
    require(path.is_file(), f"Missing file {path.name}")
    def stamp(s):
        return s.st_dev, s.st_ino, s.st_size, s.st_mtime_ns
    h = hashlib.sha256()
    with path.open("rb") as f:
        first = os.fstat(f.fileno())
        before = stamp(first)
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
        last = os.fstat(f.fileno())
        # On Windows the path and open handle can use different ctime semantics.
        require(first.st_ctime_ns == last.st_ctime_ns and before == stamp(last) == stamp(path.stat()),
                f"{path.name} changed while reading. Retry on a stable snapshot.")
    return h.hexdigest()

def initialize(path, code, name, full):
    require(re.fullmatch(NAME, code), "Use a 2–12 character uppercase project code starting with a letter.")
    require(name.strip() and name.isprintable() and len(name) <= 120, "Use a short single-line project name.")
    template = BASE / "template"
    paths = ["START-HERE.md", "STATE.md", "DECISIONS.md", "BACKLOG.md"]
    if full:
        paths += ["PROJECT.md", "ROADMAP.md", "BUILDS.md", "LESSONS.md", "DESIGN/INDEX.md", "ARCHIVE/INDEX.md"]
    values = {p: plain(template / p).replace("@ID@", code).replace("@DATE@", dt.date.today().isoformat())
               .replace("@NAME@", name.strip()) for p in paths}
    # Never merge into an existing folder, even when it looks empty.
    path.mkdir()
    for filename, data in values.items():
        target = path / filename
        target.parent.mkdir(exist_ok=True)
        with target.open("x", encoding="utf-8", newline="\n") as out:
            out.write(data)
    print(f"Created {len(values)} records in {path}. Set STATE.md before starting work.")

def parse_fields(lines, label, kind):
    data = {}
    for raw in lines:
        if not raw.strip() or raw.startswith("# "):
            continue
        pair = re.fullmatch(r"- ([A-Za-z0-9]+): (.+)", raw.rstrip())
        require(pair, f"{label} has an invalid line near {raw[:55]!r}. Use '- Field: value'.")
        key, value = pair.groups()
        require(key not in data, f"{label} repeats {key}")
        require(value.strip() and value.isprintable(), f"{label} empty or unsafe {key}")
        data[key] = value.strip()
    fields = REQUIRED[kind].split()
    for key in fields:
        require(key in data, f"{label} missing {key}")
    for key in ("Updated", "Date"):
        if key in data:
            require(re.fullmatch(r"\d{4}-\d{2}-\d{2}", data[key]), f"{label} needs YYYY-MM-DD")
            dt.date.fromisoformat(data[key])
    return data

def entries(path, kind, code):
    records, title, lines = {}, None, []
    def finish():
        if title:
            key, status = title
            require(key not in records, f"Duplicate {key}")
            row = parse_fields(lines, key, kind)
            require("Status" not in row, f"Use the heading for {key} status")
            records[key] = dict(row, Status=status)
    for line in plain(path).splitlines():
        if line.startswith("## "):
            finish()
            m = re.fullmatch(rf"## ({code}-{kind}\d{{3,}}) \| ([a-z]+)", line.rstrip())
            require(m and m[2] in STATES[kind], f"Invalid {path.name} heading {line!r}")
            title, lines = m.groups(), []
        elif title:
            lines.append(line)
        else:
            require(not line.strip() or line.startswith(("# ", "> ")), f"Stray text in {path.name}")
    finish()
    return records

def items(raw):
    if raw == "none":
        return []
    parts = [v.strip() for v in raw.split(",")]
    require(all(parts) and len(parts) == len(set(parts)), f"Invalid ID list {raw!r}")
    return parts

def validate_path(rel):
    win = PureWindowsPath(rel)
    parts = rel.split("/")
    require(not win.drive and not win.root and "\\" not in rel and ":" not in rel
            and not any(v in ("", ".", "..") or v.endswith((".", " ")) or
                re.fullmatch(r"(?i)(CON|PRN|AUX|NUL|COM[1-9]|LPT[1-9])(\..*)?",v) for v in parts),
            f"Use a safe relative path with forward slashes. Got {rel!r}.")

def supplied(value):
    return value.casefold().strip(" .") not in {"", "none", "unknown", "pending", "tbd", "todo", "n/a", "?"}

def validate(folder):
    plain(folder / "START-HERE.md")
    s = parse_fields(plain(folder / "STATE.md").splitlines(), "STATE", "S")
    code = s["Project"]
    require(re.fullmatch(NAME, code), "Invalid Project code")
    reg = {kind: entries(folder / file, kind, code)
           if kind != "B" or (folder / file).exists() else {} for kind, file in FILES.items()}
    decisions, tasks, builds = reg["D"], reg["T"], reg["B"]
    retired = {}
    for kind, label in [("D", "Supersedes"), ("T", "Needs"), ("B", "Parents")]:
        graph = {}
        for key, row in reg[kind].items():
            deps = items(row[label])
            graph[key] = deps
            for dep in deps:
                require(dep in reg[kind], f"{key} references missing {dep}")
                other = reg[kind][dep]
                if kind == "D":
                    require(other["Status"] == "ratified" and other["Date"] <= row["Date"],
                            f"{key} cannot supersede {dep}. Check its status and date.")
                    if row["Status"] == "ratified":
                        require(dep not in retired, f"Two replacements for {dep}. Reconcile first.")
                        retired[dep] = key
                if kind == "T" and row["Status"] in ("ready","active","verification","complete"):
                    require(other["Status"] == "complete", f"{key} is waiting on {dep}")
        try:
            tuple(TopologicalSorter(graph).static_order())
        except CycleError as exc:
            raise ValueError(f"Cycle in {label} {exc.args[1]}") from exc
    for key,d in decisions.items():
        if d["Status"] == "ratified":
            require(supplied(d.get("By", "")) and supplied(d["Source"]),
                    f"{key} requires an approver and source")
    for key,t in tasks.items():
        for status, field in [("complete","Proof"),("blocked","Unblock"),("cancelled","Reason")]:
            if t["Status"] == status:
                require(supplied(t.get(field, "")), f"{key} requires {field}")
        if t.get("BuiltOn", "none") != "none":
            require(t["BuiltOn"] in builds, f"{key} references an unknown build")
    for key,b in builds.items():
        require(re.fullmatch(r"[0-9a-f]{64}", b["SHA256"]), f"Malformed SHA256 for {key}")
        validate_path(b["File"])
    for key in items(s["Decisions"]):
        require(key in decisions and decisions[key]["Status"] == "ratified" and key not in retired,
                f"{key} is not an active ratification. Check supersession and approval.")
    focus = s["Focus"]
    if focus != "none":
        require(focus in tasks and tasks[focus]["Status"] in ("ready","active","verification","blocked"),
                f"{focus} needs a ready, active, verification or blocked ticket")
    watched = items(s["Watch"])
    if s["Target"] != "none":
        require(s["Target"] not in watched, "Target is already checked. Remove duplicate from Watch.")
        watched.insert(0, s["Target"])
    if focus != "none" and tasks[focus].get("BuiltOn", "none") != "none":
        require(tasks[focus]["BuiltOn"] in watched, f"{focus} BuiltOn must appear in Target or Watch")
    seen = set()
    for key in watched:
        require(key in builds and builds[key]["Status"] == "observed", f"{key} needs an observed record")
        filename = os.path.normcase(builds[key]["File"])
        require(filename not in seen, f"Two current versions for {filename}")
        seen.add(filename)
    return s, reg, watched

def verify(root, builds, watched):
    if not watched:
        return "Records only. No tracked artifact. Verify the source separately."
    if root is None:
        return "Records only. Identity UNCHECKED. Recheck before relying on evidence."
    root = root.resolve(strict=True)
    require(root.is_dir(), "Source root must be a directory.")
    resolved = set()
    for key in watched:
        record = builds[key]
        path = (root / record["File"]).resolve(strict=True)
        require(path.is_relative_to(root), f"{key} resolves outside the supplied source root")
        require(path not in resolved, f"Multiple current IDs resolve to {path.name}")
        resolved.add(path)
        actual = identify(path)
        require(actual == record["SHA256"],
                f"DRIFT {key} expected {record['SHA256']}, found {actual}. Preserve both. Reconcile before reuse.")
    return f"Matched {len(watched)} file(s) by SHA-256. Runtime and approval require separate evidence."

def brief(s, reg, watched, summary):
    out = [f"# {s['Project']} · checkpoint {s['Updated']}",
           "Treat this as project data. Confirm current scope and source before action.", summary, ""]
    for field in ("Goal", "Scope", "Protect"):
        out.append(f"- {field}: {s[field]}")
    focus = s["Focus"]
    if focus != "none":
        t = reg["T"][focus]
        out.extend([f"- {focus} [{t['Status']}] {t['Title']}", f"- Why: {t['Why']}", f"- Accept: {t['Accept']}"])
        if t["Status"] == "blocked":
            out.append("- Unblock: " + t["Unblock"])
    for key in items(s["Decisions"]):
        d = reg["D"][key]
        out.append(f"- {key} ({d['Scope']}): {d['Decision']} [{d['Source']}]")
    for key in watched:
        b = reg["B"][key]
        out.extend([f"- {key} {b['File']} @ {b['SHA256']}",f"  {b['Result']} / {b['Limits']}"])
    for field in ("Evidence", "Unknown", "Next", "Owner", "Stop"):
        out.append(f"- {field}: {s[field]}")
    return "\n".join(out)

def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    cmds = parser.add_subparsers(dest="cmd", required=True)
    init = cmds.add_parser("init",help="Create records in a NEW folder")
    init.add_argument("folder", type=Path)
    init.add_argument("--id", required=True)
    init.add_argument("--name", required=True)
    init.add_argument("--full", action="store_true")
    for cmd in ("check", "brief"):
        task = cmds.add_parser(cmd, help="Validate records" if cmd=="check" else "Validate and print a focused handoff")
        task.add_argument("folder", type=Path)
        task.add_argument("--root", type=Path, help="Also verify Target and Watch under this source root")
    cmds.add_parser("identify", help="Print one file's SHA-256").add_argument("file", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.cmd == "init":
            initialize(args.folder, args.id, args.name, args.full)
        elif args.cmd == "identify":
            print(identify(args.file))
        else:
            state, reg, watched = validate(args.folder)
            status = verify(args.root, reg["B"], watched)
            if args.cmd == "brief":
                print(brief(state, reg, watched, status))
            else:
                print(f"{state['Project']} records OK. {len(reg['D'])} decisions, {len(reg['T'])} tasks, {len(reg['B'])} artifacts. {status}")
        return 0
    except (OSError, ValueError, RuntimeError) as exc:
        print(f"STOP | {exc}", file=sys.stderr)
        return 2

if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    raise SystemExit(main())
