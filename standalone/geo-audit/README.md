# GEO Audit

An open-source agent skill and command-line audit for improving how easily AI
answer engines can discover, understand, and cite useful web content.

The tool checks returned HTML, crawler access, page structure, direct answers,
specific evidence, chunk independence, readability, and hidden
model-targeted instructions. It writes an evidence-backed Markdown scorecard
with a 30-day starting plan.

## Install in three steps

### 1. Install the auditor

```bash
pip install geo-audit
```

Requires Python 3.10 or later. There are no browser, NLTK, or corpus downloads.

### 2. Add the skill to Claude Code

```bash
git clone https://github.com/multiplai-ai/geo-audit.git
cp -r geo-audit/skills/geo-audit ~/.claude/skills/
```

### 3. Ask

> Audit these priority pages for AI search visibility and give me an evidence-backed 30-day plan.

The agent will ask for the domain, priority pages, audience, offers, and target
questions before it audits a larger set.

## Other agents

- **Cursor:** copy `skills/geo-audit` to `~/.cursor/skills/geo-audit`.
- **Codex:** copy `skills/geo-audit` to `~/.codex/skills/geo-audit`.

This repository does not include an MCP server, so it does not claim a
one-click Claude Desktop integration. The Python CLI works in any terminal.

## Command line

Audit one page:

```bash
geo-audit https://example.com --output audit
```

Audit a CSV whose first column is named `url`:

```bash
geo-audit --urls priority-pages.csv --output audit
```

Use `--json` to print a machine-readable summary in addition to the Markdown
reports. A successful run exits `0`; a mixed batch exits `1`; a completely
failed batch exits `2`.

## What the score means

The content score is a transparent prioritization heuristic. It is not an
industry benchmark or a guarantee of rankings, citations, traffic, or revenue.
Read the evidence beside every signal and manually review the rendered page.

Notable scoring choices:

- Plain language is rewarded: estimated Flesch-Kincaid grade 6–12 receives full
  readability credit, with grade 8–12 shown as the target.
- Readability uses a built-in deterministic syllable estimate, so first run
  never downloads NLTK `cmudict`.
- Hidden menus and accessibility helpers are not prompt injection. The risk
  flag requires both hidden content and model-targeted instruction language.
- Missing `llms.txt` is informational and does not reduce the score.

## Examples

Generated reports for public or fictional pages are in [`examples/`](examples/):

- [`example-com_audit.md`](examples/example-com_audit.md)
- [`iana-org-help-example-domains_audit.md`](examples/iana-org-help-example-domains_audit.md)
- [`fictional-acorn-workshop_audit.md`](examples/fictional-acorn-workshop_audit.md)

## Development

```bash
python -m venv .venv
. .venv/bin/activate
python -m pip install -e '.[dev]'
pytest
```

Fresh-install smoke check:

```bash
python -m build
python -m venv /tmp/geo-audit-smoke
/tmp/geo-audit-smoke/bin/pip install dist/geo_audit-*.whl
/tmp/geo-audit-smoke/bin/geo-audit https://example.com --output /tmp/geo-audit-output
```

## License

MIT © 2026 MultiplAI
