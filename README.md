# LangLink dsh plugin market

Public plugin market index for LangLink DeepSeek Harness (dsh) plugins.

## Add the market

In dsh, open **Plugins → Discover**, add this index URL:

```text
https://langlink-tech.github.io/dsh-market/index.json
```

## Available plugins

- `@langlink/dsh-l10n` — LangLink localization tools: XLIFF/SDLXLIFF, TM/term matching, deterministic QA, translate/polish, DOCX/XLSX/PPTX extraction/backfill.
  - npm: https://www.npmjs.com/package/@langlink/dsh-l10n
  - source: https://github.com/langlink-tech/langlink-harness-toolsets
- `@langlink/dsh-memoq` — LangLink memoQ Desktop connector: Preview bidirectional bridge, staging pool, confirmed feedback, and DSH live LLM+TM/TB MT fallback.
  - npm: https://www.npmjs.com/package/@langlink/dsh-memoq
  - source: https://github.com/langlink-tech/langlink-harness-toolsets

## Format

The index follows the official dsh plugin market index format 1:

- [plugin-market-index](https://www.npmjs.com/package/@deepseek-ai/dsh-plugin-market-index)
- [plugin-market](https://www.npmjs.com/package/@deepseek-ai/dsh-plugin-market)

## Verify an update

Run `python -m pytest -q` with Python 3.12 and pytest to check the index offline.
Before publishing an index update, run `python scripts/check_market.py --registry`
or manually dispatch CI. This read-only comparison checks the newest entry for
each plugin against npm's `latest` tag, identity, deprecation status, DSH range
and publication time. A mismatch calls for manual review. CI never changes a
version or installs a plugin.

The current releases require Node.js 22 or later. Check the actual packaged
tools on a compatible DSH host before promoting a release. Keep previous
entries in descending version order so older clients can select a compatible
release. To roll back a promotion, revert the affected index entry and verify
the served index separately. Registry drift is expected during a deliberate
hold.
