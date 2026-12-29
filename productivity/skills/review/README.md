# Review

Review a deliverable or process against named acceptance criteria. Use specialist owners for code, design and documentation checks.

## Use this for

- hard-nosed code or plan review
- automated review pipelines
- executive questioning and "grill me" sessions
- forcing scope clarity before committing to action

## Install

From the source clone, select a target project and preview the managed install.

```bash
./scripts/plugins install --project /path/to/project --dry-run skill:productivity/review
./scripts/plugins install --project /path/to/project skill:productivity/review
```

Codex `$skill-installer` path:

```text
https://github.com/alvarovillalbaa/plugins/tree/main/productivity/skills/review
```

## Notes

This skill is intentionally intense. It is best used when the point is to surface weakness, ambiguity, or hidden risk instead of to draft something quickly. The full operating modes are in [`SKILL.md`](./SKILL.md).
