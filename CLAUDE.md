@AGENTS.md

## Claude Code

- `AGENTS.md` is the single source of project rules. Change rules there, not here.
- Start each session by finding the first unticked phase in `docs/PLAN.md` and saying which tasks you will do.
- Use plan mode before touching any upstream file that has no `// KeyPad:` hook yet.
- Don't read Gboard's code, even if a decompiler or MCP server such as Zword, REA or Ghidra is available. See `AGENTS.md`.
- Before finishing, run the unit tests and `git grep -n "KeyPad:"`, and list any new hooks in upstream files.
