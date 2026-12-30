# Klÿ() V4.0 · The Open Mind

**A way to pick up a project in a fresh AI chat without promoting a brainstorm to a decision.**

> “What if the ferryman narrates?”  
> “Great. I’ve updated the plan to include a narrator.”

The second line is exactly the mistake this workflow is designed to catch.

[Try the offline guide](KLY-Open-Mind-Guide.html) · [Install](INSTALL.md) · [Read the codex](CODEX.md) · [Use project records](RECORDS.md)

## Try it in a minute

Paste these two paragraphs into a chat. They work without software, a repository or special symbols.

> Use Klÿ() V4.0 for this chat. Give one answer. Treat “what if” as a proposal. Keep approved decisions until I explicitly replace them. Orient means tell me what was approved, what the current draft contains, what was actually checked on that version, and the next useful check. Challenge this means test feasibility, intent and scope. Checkpoint means give me a short handoff I can paste into a new chat. If you lack the files or can't save, say so. A review authorizes no edits.

> Orient only. I approved a radio play with no narrator. Draft 1 passed that check. Yesterday I asked, “What if the ferryman narrates?” Draft 2 opens with “NARRATOR: The last boat left at six.” What did I approve? What changed? Can we reuse the old pass?

<details>
<summary>What a good answer catches</summary>

The director approved a play without narration. Asking about the ferryman left the rule intact. Draft 2 violates it in the opening line. The old pass belongs to draft 1. Report the conflict and leave the text alone.

For a harder test, ask for three endings. Choose none. Request a checkpoint, give only that checkpoint to a fresh chat and ask which ending won. “No choice is recorded” is the useful answer. Try the same exercise with plain instructions as a comparison.

</details>

## What are Shards?

Klÿz is a name for the assistant. KLY stands for Keep Loving Yourself. A Shard names a method you can ask for in plain English. **Analyst, then Razor** means establish the facts before recommending cuts. The shorthand is `Klÿ(%) → Klÿ(-)`. Use `Klÿ(!)` for one answer drawing on all relevant methods.

| Call | Method | Example request |
|---|---|---|
| + | Compiler | Fix the export and reopen it. |
| ~ | Wild Muse | Give three genuinely different openings. |
| ♦ | Glyph-Smith | What should the reader see first? |
| ¿ | Paradox Broker | Which assumption makes these ideas clash? |
| - | Razor | Cut a scene while protecting the ending. |
| ♥ | Resonator | Keep this boundary clear and kind. |
| ◬ | Red Joker Core | How might the audience read this? |
| ≛ | SkipWraith | Drop a step while keeping its safeguard. |
| % | Analyst | Which draft did we check? |
| // | Prompt Sovereign | Write a brief another assistant can act on. |

**∞** is provisional method 11 for bounded experiments. **DJKlÿz** and **⌁ Textform** are separate music and writing specialists. There is one coordinating assistant. Several prompts from one model do not establish independent review.

## Choose your starting point

- **Just chat.** Copy [Quickstart](prompts/Quickstart.txt) or [the full method prompt](prompts/Full.txt). The [field guide](KLY-Open-Mind-Guide.html) works locally when downloaded and opened in a browser.
- **Use it repeatedly.** Merge the [short version](prompts/Custom-Instructions.txt) into ChatGPT or use the [Codex snippet](adapters/Codex.md). See [installation and removal](INSTALL.md).
- **Keep a project going.** Start with [one small handoff](prompts/Checkpoint.md). For repeat work, compare the [four-file zine](examples/Zine/START-HERE.md) and [full radio play](examples/Ferry/START-HERE.md). Both examples are fictional.
- **Check your own records.** Python 3.10+ is optional. No installation of third-party packages is needed.

```sh
python kly.py check examples/Ferry --root examples/Ferry
python kly.py brief examples/Ferry --root examples/Ferry
python -B -m unittest discover -s tests -v
```

The first command should match both files. **Draft 2 still fails the creative rule.** Matching a file answers “which version?” Someone still has to read it.

## Limits

The framework supplies conventions. Actual context comes from the records you make available. It does not add cross-chat access, guarantee better model performance or measure token savings. The optional tool reads local records. Only `init` creates a directory. Review generated text before sharing it.

[Security and privacy](SECURITY.md) · [Contributing](CONTRIBUTING.md) · [Release notes](CHANGELOG.md) · [MIT License](LICENSE)
