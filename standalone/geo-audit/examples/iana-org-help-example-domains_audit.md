# GEO Audit: Example Domains

**URL:** https://www.iana.org/help/example-domains
**Audit date:** 2026-12-01
**Heuristic content score:** 80.6/100
**Word count:** 117

> This score is a transparent prioritization heuristic, not an industry benchmark or a promise of rankings, citations, traffic, or revenue.

## Technical Evidence

- **[PASS] AI crawler access:** Allowed for checked crawlers
- **[PASS] llms.txt (optional):** Not present (404); optional and not scored
- **[PASS] HTML content:** 117 words available in returned HTML
- **[REVIEW] Canonical tag:** No canonical tag found
- **[REVIEW] Structured data:** No JSON-LD or microdata found
- **[PASS] Indexing directives:** No restrictive robots meta directive found

## Content Signals

| Signal | Score | Weight | Evidence |
|---|---:|---|---|
| first_30_answer | 100/100 | High | Direct answer pattern: yes; H1 topic echoed: yes |
| question_headings | 40/100 | Medium | 0/1 H2 headings match audience questions |
| specific_evidence | 100/100 | High | Found 5 numeric detail(s), 0 source cue(s), and 5 multi-word named entities |
| definitive_openings | 50/100 | Medium | 1/2 sections open with a direct claim |
| chunk_independence | 100/100 | High | 2/2 sections stand alone |
| balanced_tone | 100/100 | Medium | 1 promotional superlative(s) across 117 words |
| readability | 100/100 | Low | Estimated Flesch-Kincaid Grade: 11.1 (target: 8-12; clear grade 6-12 receives full credit) |
| content_depth | 35/100 | Medium | 117 words (thin for most explanatory pages) |

## Risk Review

- **[CLEAR] Prompt injection:** No hidden model-targeted instructions found

## Priority Actions

| Priority | Action | Evidence | Validation |
|---|---|---|---|
| Next | Resolve the canonical tag finding. | No canonical tag found | Rerun the Canonical tag check and confirm it passes. |
| Next | Resolve the structured data finding. | No JSON-LD or microdata found | Rerun the Structured data check and confirm it passes. |
| Next | Use descriptive headings that match real audience questions. | 0/1 H2 headings match audience questions | Rerun the audit and manually review the question headings evidence. |
| Next | Open sections with a direct claim before adding context. | 1/2 sections open with a direct claim | Rerun the audit and manually review the definitive openings evidence. |
| Next | Add the missing explanation needed for the page's purpose; do not pad for word count. | 117 words (thin for most explanatory pages) | Rerun the audit and manually review the content depth evidence. |

## Quotable Passages

- [Further Reading] IANA-managed Reserved Domains Special-Use Domain Names (RFC 6761) Reserved Top Level DNS Names (RFC 2606)
- [(intro)] Instructions and Guides A number of domains such as example.com and example.org are maintained
for documentation purposes.
- [(intro)] They are not
available for registration or transfer.

## 30-Day Starting Plan

### Days 1–7 — access, accuracy, and direct answers
- Confirm the priority URLs, returned HTML, indexing rules, and business questions with the page owner.

### Days 8–21 — evidence and page structure
- Resolve the canonical tag finding.
- Resolve the structured data finding.
- Use descriptive headings that match real audience questions.
- Open sections with a direct claim before adding context.
- Add the missing explanation needed for the page's purpose; do not pad for word count.

### Days 22–30 — validate and learn
- Rerun the audit and compare each finding, not only the overall score.
- Manually verify claims, citations, and rendered page content.
- Record any dated AI-answer sample separately from measured search performance.

## Limits

- This automated pass does not measure AI-answer mention share or causal impact.
- Browser-rendered content may differ from returned HTML.
- Recommendations require editorial and technical judgment before publication.
