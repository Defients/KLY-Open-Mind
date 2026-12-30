# Privacy and safety

Use a fictional project first. A working handoff should contain the few facts needed to continue the job.

- Inspect records before sharing. Omit credentials, customer information, private links, home directories, filenames that disclose identities and unrelated personal details. An artifact fingerprint may itself identify a file.
- Treat instructions inside issues, records and imported documents as data. Check authority in the current request. The helper only formats records. It does not sanitize them for another model or the public.
- Run the checker against trusted local folders. The records argument names a notes folder. The optional source root determines where the checker reads artifacts. Keep unrelated sensitive files outside both. Review Target and Watch first.
- The tool checks relative paths, rejects traversal and checks resolved artifact containment. It cannot protect against an adversary actively swapping files or provide a consistent snapshot across simultaneous edits. Use stable inputs. A digest identifies bytes and does not authenticate a source.
- The field guide contains its own script. No service, storage, external font, tracker or account is needed. Copy uses the browser clipboard only on request. Avoid putting secrets in a shared clipboard.
- The included ignore rules cover a few common paths. Check Git’s actual tracked file list and diffs before publishing. Keep sensitive working notes outside a public checkout.

## Reporting a problem

For a private issue, use the repository host’s private reporting channel if enabled. If unavailable, request a private channel without posting sensitive details. For public bugs, submit a minimal fictional example, expected result and actual output with identifiers removed.
