# Hand off to Antigravity CLI

Run one of these from the project checkout with the selected model ID. Use a known matching model for a requested family, and clarify any remaining choice. Keep normal permissions. Give the child its own identity and a clean input stream.

```sh
# In the child environment only
unset LOOM_ORDER LOOM_GATE_BY LOOM_BY_HAND LOOM_HARNESS LOOM_SESSION LOOM_AGENT LOOM_ACTOR
unset CODEX_THREAD_ID ANTIGRAVITY_AGENT ANTIGRAVITY_CONVERSATION_ID CLAUDECODE CLAUDE_CODE_SESSION_ID

# Fresh
agy --model "$model" -p "$role $id" </dev/null

# Resume the exact conversation by ID
agy --model "$model" --conversation "$session" -p "$role $id" </dev/null
```

Keep credentials and parent history out of the prompt. Report launch, model or access failures. Check Loom for the posted result even when the process succeeds.
