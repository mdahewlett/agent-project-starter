---
paths:
  - 'AGENTS.md'
  - 'CLAUDE.md'
  - '.claude/rules/**'
---

# Writing rules

- State the instruction concisely; retain rationale only when it changes how a boundary or exception should be applied.
- Use a short generic example only when needed to make a rule unambiguous. Remove project anecdotes, dated filenames, and long incident narratives from reusable guidance.
- Keep one rule per bullet; split independent instructions.
- Lead with the action, followed by its qualifier or exception.
- Promote recurring incubating feedback into the appropriate rule section, then delete the duplicate note.
- Scope a rule with the documented `paths` frontmatter. Keep guidance global only when it applies across the project.
- Keep one canonical version of each rule. `AGENTS.md` links to detailed rule files; `CLAUDE.md` imports `AGENTS.md` rather than copying it.
- Keep written exceptions aligned with automated checks and update both when a boundary changes.
