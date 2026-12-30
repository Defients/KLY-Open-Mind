# Choose where the instructions apply

Start with one conversation. Keep a copy of your existing instructions before merging text. All snippets are ordinary UTF-8 text and can be inspected first.

## One chat or another assistant

1. Copy [Quickstart](prompts/Quickstart.txt) for the core behavior or [Full](prompts/Full.txt) for the complete call list.
2. Add the [ferry test](prompts/Try-it.txt) or your own task.
3. For continuation, paste a reviewed [checkpoint](prompts/Checkpoint.md) and the material needed to verify it. A model without file access can still work from the text you provide.

Stop using the prompt when the task ends. Keep anything you need before closing the chat.

## ChatGPT

**One project.** In the project menu open Project settings and enter the [short instructions](prompts/Custom-Instructions.txt) in Instructions. Merge any global preferences you still want because project instructions take precedence there. Add only project files you intend to share with the service. Start a fresh chat in that project.

**Account defaults on web or desktop.** Open Settings → Personalization → Custom instructions. Choose ChatGPT if shown. Enable customization if prompted. Merge the short text into ChatGPT instructions and save. It is under 1,500 characters on its own. Check the combined length, preserve your existing requirements and keep private project details elsewhere.

**Remove.** Delete the added block or restore your earlier text in the same settings. Removing instructions does not erase existing chats or uploaded files.

[OpenAI custom instructions](https://help.openai.com/en/articles/8096356) · [Project settings](https://help.openai.com/en/articles/10169521)

## Codex

**One repository.** Read [the Codex snippet](adapters/Codex.md). Copy the section between its markers, including the markers, into the project’s applicable AGENTS.md. Create that file if appropriate. Keep existing build commands, safety requirements and review policy. If the folder has an active AGENTS.override.md, inspect that file first. Codex selects one file per directory. The override takes priority.

**All local projects.** Use the same merge in your Codex home, normally `~/.codex/AGENTS.md` or `$CODEX_HOME/AGENTS.md` when configured. Use one scope initially to avoid repeating guidance. More specific instructions may override the defaults. Long instruction chains can be truncated. The default combined limit is 32 KiB.

On Windows, this PowerShell block prints the typical active file paths without changing anything.

```powershell
& {
    $folder = if ($env:CODEX_HOME) { $env:CODEX_HOME } else { Join-Path $HOME '.codex' }
    foreach ($file in 'AGENTS.override.md','AGENTS.md') {
        $path = Join-Path $folder $file
        Write-Output "$path  exists=$(Test-Path -LiteralPath $path)"
    }
}
```

On macOS or Linux, inspect the same directory with `ls -la "${CODEX_HOME:-$HOME/.codex}"`. Use a UTF-8 editor for the merge. If the directory is absent, create it in the intended location. No installer or elevated permissions are required by this kit.

**Check.** Start a new Codex session in the intended repository. For global settings, also try an unrelated repository with no local copy. Ask “Which instruction files apply? What does orient mean? What would you do if I asked for a critique only?” Expect a read-only orientation and a verdict without edits. If the answer is surprising, inspect the actual active path, overrides, combined size and session start time.

**Remove.** Delete only the marked section. If other changes were made later, merge them instead of restoring an obsolete backup. Restart the session. [Codex instruction discovery](https://developers.openai.com/codex/guides/agents-md/)

## Optional project records

From the extracted folder, run one of these commands for a **new** folder under an existing parent. Replace `python` with `python3` or `py -3` where appropriate.

```sh
python kly.py init Continuity --id SEA --name "Last Ferry"
python kly.py init FullNotes --id SEA --name "Last Ferry" --full
```

Set the goal, scope and first check in STATE.md. The tool never installs instructions into your editor, project or account. See [the record format](RECORDS.md). To remove the helper, keep your records, then remove the separate tool copy if you no longer need it. No background process or network service is installed.
