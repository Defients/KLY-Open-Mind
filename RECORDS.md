# Working with the records

**The Markdown is the project record.** The optional Python helper creates a folder, reads records, checks references, compares file identities and prints a brief. It never writes into a folder that already exists. Edit the records yourself or let an authorized agent maintain them. No service, package install, automatic sync or permanent memory is involved.

## Starting in PowerShell

Run these from the extracted kit directory with Python 3.10+ and a new destination under an existing parent. Substitute your real name, code and path. Use `--full` for the expanded template. Without Python, copy the corresponding files from template and replace `@NAME@`, `@ID@` and `@DATE@`.

```powershell
python kly.py init Continuity --id LAB --name "Creation Lab"
python kly.py check Continuity
python kly.py brief Continuity
python kly.py check examples/Ferry --root examples/Ferry
python kly.py identify examples/Ferry/scripts/draft-2.txt
python -B -m unittest discover -s tests -v
```

`check` and `brief` use the **records folder** as the first argument. The optional `--root` points to a separate source directory. Supply it only for trusted, authorized files. Without it, the checker explicitly reports that identity is unchecked. With it, Target and every Watch ID must match the recorded SHA-256. An unexpected change, unavailable file or invalid record stops the brief with exit code 2. An exit code of 0 means only the stated checks passed. A new empty project is valid for orientation.

The Ferry example is frozen. Even a change of line endings will change a file digest. Use `python kly.py brief examples/Ferry` to read the historical checkpoint without a live claim. Recheck identity at point of use. No file check locks a concurrent editor or observes unsaved work.

## Format

Use UTF-8 text. In machine-read files, use one single-line `- Field: value` per field. Keep prose in linked design notes. Dates use YYYY-MM-DD. Set dates from the project timezone and correct the initializer’s local date if needed. IDs use a stable uppercase prefix of 2–12 letters or digits beginning with a letter, a hyphen, D, T or B, and at least three digits. Allocate sequentially. Every list is comma-separated or exactly `none`. Keep original identifiers on changes. Case matters.

**STATE.md** contains the fields in template/STATE.md, in any order. Project is the prefix. Focus is one ready, active, verification or blocked ticket, or none. Target is one observed artifact or none. Watch lists supporting artifacts whose change could invalidate the main conclusion. Decisions lists the relevant active ratifications only. The handoff is intentionally narrow. Consult the full ledger when the topic changes. The brief includes these selected records and the short checkpoint. It will print their content verbatim, so review privacy and scope before sharing it.

**Ledgers** use one top-level title, optional `> ` inbox or instructions above records, and a `## ID | status` heading per entry. Extra unique alphanumeric fields are allowed but the checker ignores them. No nested Markdown or inline comments in parsed fields. Keep each parsed file under 2 MB. The full template’s PROJECT, ROADMAP, LESSONS, DESIGN and ARCHIVE accept free-form text. Archive bulky explanations and closed attachments first. Leave concise ID records where referenced.

### Decision example · fictional test data

```md
## LAB-D001 | ratified

- Date: 2026-12-01
- Decision: Use the square icon on the workshop handout.
- Scope: Workshop handout only
- Why: It fits the printed margin.
- Source: Example approval A in the demo
- By: Demo owner
- Supersedes: none

## LAB-D002 | proposed

- Date: 2026-12-02
- Decision: Use the circular icon on the workshop handout.
- Scope: Workshop handout only
- Why: It matches the event badge.
- Source: Example draft B
- Supersedes: LAB-D001
```

Valid states are `proposed`, `ratified` and `declined`. A proposal leaves LAB-D001 active. After actual approval, update LAB-D002 with the approval date, source, By and ratified state. Update STATE to use LAB-D002. Keep LAB-D001 unchanged. A second approved replacement of LAB-D001 must be reconciled against the active successor. A replacement may retire several named active decisions only if those scopes were explicitly covered.

### Work example

```md
## LAB-T001 | ready

- Title: Check the printed icon.
- Why: Thin lines vanished on the first proof.
- Accept: At actual size both outside edges and the center gap are visible.
- Needs: none
```

Valid states are `backlog`, `ready`, `active`, `verification`, `blocked`, `complete` and `cancelled`. Needs lists ticket IDs. Ready through completion require completed prerequisites. Blocked needs Unblock, cancelled needs Reason and complete needs Proof. Add BuiltOn for artifact-dependent checks and identify the exact test, conditions, result and evidence in Proof. For a focused ticket, BuiltOn must appear in Target or Watch. The checker rejects stand-alone placeholders such as TBD, unknown or pending for approvers, authority sources and required completion, blocking or cancellation details. A focused ticket that has closed must be replaced in STATE or set to none. Current state is validated, transitions require human or agent judgment.

### Artifact example

```md
## LAB-B001 | observed

- Date: 2026-12-01
- File: samples/abc.txt
- SHA256: ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad
- Parents: none
- Basis: Local file containing exactly the three ASCII bytes abc without newline
- Result: Contents identified.
- Limits: No printing test.
```

Use `observed` for measured files and `reported` for receipts that were not independently checked. Use relative paths with forward slashes under the explicit source root. Parent IDs describe direct lineage only. `none` makes no parent assertion. Hash a stable file with identify. Add a new ID for new bytes even at the same path. A light project can add BUILDS.md at any time.

**Scope of validation.** The helper checks required fields, statuses, references, dependency cycles, replacement conflicts, active selections and any requested file identities. It cannot authenticate an approver, judge the quality of evidence, detect every semantic contradiction, prove completeness of Watch, verify a remote deployment or establish safe execution of a project. Review records and tools from unfamiliar sources before using them.
