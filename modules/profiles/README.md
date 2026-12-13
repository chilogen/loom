# Saved role assignments

A person can specify a harness, model and session for this task in conversation. To reuse a choice, run `./loom enable profiles` and add a TOML file for each choice under `project/profiles/`. For example, save the following as `studio.toml` after replacing the model placeholders with IDs supported by the target tools.

```toml
description = "Gemini develops and GPT independently plays"
drivers = ["antigravity"]
when = "For routine development with an independent GPT assessment."

[roles]
developer = { harness = "antigravity", model = "<gemini-id>", session = "resume-or-new" }
play-acceptor = { harness = "codex", model = "<gpt-id>", session = "fresh" }
```

The filename stem names the profile. Only `roles` is required. Use enabled short role names. This example requires `dev` and `playable-acceptance`. Enabling profiles creates no roles or work. `drivers` limits the default list to the named driving tools. Omit it to share a profile. The driver interprets `when` as plain language. Omit it for general use.

`./loom profile` lists current choices. Preview another driver with `--harness codex` or see every choice with `--all`. Read the whole assignment with `./loom profile studio`. Files take effect immediately and `./loom check` validates them offline. To reverse the arrangement change the harness and model of each role, keeping session requirements with the role.

The target adapter must provide launch help. `fresh` starts clean, `resume` requires the exact previous conversation and `resume-or-new` permits a clean start if that conversation is unavailable. An interactive role stays with the human. A profile neither launches a worker nor proves which model performed the work.
