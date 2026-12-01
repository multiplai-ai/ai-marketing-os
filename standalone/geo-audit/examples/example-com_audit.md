# GEO Audit: Example Domain

**URL:** https://example.com
**Audit date:** 2026-12-01
**Heuristic content score:** 65.8/100
**Word count:** 25

> This score is a transparent prioritization heuristic, not an industry benchmark or a promise of rankings, citations, traffic, or revenue.

## Technical Evidence

- **[PASS] AI crawler access:** No robots.txt found (404); crawlers are allowed by default
- **[PASS] llms.txt (optional):** Not present (404); optional and not scored
- **[REVIEW] HTML content:** 25 words available in returned HTML
- **[REVIEW] Canonical tag:** No canonical tag found
- **[REVIEW] Structured data:** No JSON-LD or microdata found
- **[PASS] Indexing directives:** No restrictive robots meta directive found

## Content Signals

| Signal | Score | Weight | Evidence |
|---|---:|---|---|
| first_30_answer | 70/100 | High | Direct answer pattern: yes; H1 topic echoed: no |
| question_headings | 30/100 | Medium | No H2 headings found |
| specific_evidence | 25/100 | High | Found 0 numeric detail(s), 0 source cue(s), and 0 multi-word named entities |
| definitive_openings | 100/100 | Medium | 1/1 sections open with a direct claim |
| chunk_independence | 100/100 | High | 1/1 sections stand alone |
| balanced_tone | 100/100 | Medium | 0 promotional superlative(s) across 25 words |
| readability | 70/100 | Low | Too short for a reliable readability estimate; not penalized |
| content_depth | 35/100 | Medium | 25 words (thin for most explanatory pages) |

## Risk Review

- **[CLEAR] Prompt injection:** No hidden model-targeted instructions found

## Priority Actions

| Priority | Action | Evidence | Validation |
|---|---|---|---|
| Now | Resolve the html content finding. | 25 words available in returned HTML | Rerun the HTML content check and confirm it passes. |
| Now | Add attributable sources, dates, examples, and specific entities where useful. | Found 0 numeric detail(s), 0 source cue(s), and 0 multi-word named entities | Rerun the audit and manually review the specific evidence evidence. |
| Next | Resolve the canonical tag finding. | No canonical tag found | Rerun the Canonical tag check and confirm it passes. |
| Next | Resolve the structured data finding. | No JSON-LD or microdata found | Rerun the Structured data check and confirm it passes. |
| Next | Use descriptive headings that match real audience questions. | No H2 headings found | Rerun the audit and manually review the question headings evidence. |
| Next | Add the missing explanation needed for the page's purpose; do not pad for word count. | 25 words (thin for most explanatory pages) | Rerun the audit and manually review the content depth evidence. |

## Quotable Passages

- [(intro)] This is not a service; avoid relying on it for testing and monitoring purposes.
- [(intro)] This domain is for use in documentation examples without needing permission.

## 30-Day Starting Plan

### Days 1–7 — access, accuracy, and direct answers
- Resolve the html content finding.
- Add attributable sources, dates, examples, and specific entities where useful.

### Days 8–21 — evidence and page structure
- Resolve the canonical tag finding.
- Resolve the structured data finding.
- Use descriptive headings that match real audience questions.
- Add the missing explanation needed for the page's purpose; do not pad for word count.

### Days 22–30 — validate and learn
- Rerun the audit and compare each finding, not only the overall score.
- Manually verify claims, citations, and rendered page content.
- Record any dated AI-answer sample separately from measured search performance.

## Limits

- This automated pass does not measure AI-answer mention share or causal impact.
- Browser-rendered content may differ from returned HTML.
- Recommendations require editorial and technical judgment before publication.
