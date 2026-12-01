---
name: geo-audit
description: Use when auditing how easily AI answer engines can discover, understand, and cite a website, or when prioritizing evidence-backed GEO and AI search visibility improvements.
---

# GEO Audit

Evaluate whether important pages are accessible, understandable, trustworthy,
and useful to cite. Produce evidence and recommendations, not promises of
rankings, mentions, citations, traffic, or revenue.

## Start

Ask for:

- The primary domain and priority page URLs.
- The business, audience, offers, and desired outcome.
- The questions or topics for which the organization wants to be useful.
- Optional competitors and first-party performance exports.

If no priority pages are supplied, propose a small list and explain each
selection. Get confirmation before auditing more than five pages.

## Run the reproducible page check

For each confirmed public URL:

```bash
geo-audit https://example.com/priority-page --output geo-audit-output
```

For a batch, put one URL per row in a CSV headed `url`, then run:

```bash
geo-audit --urls priority-pages.csv --output geo-audit-output
```

Treat the score as a transparent triage heuristic, not an industry benchmark.
Read the evidence for each signal. Manually confirm rendered content,
restrictions, claims, authorship, and citations before recommending a change.

## Evidence inventory

Record each source, date range, and status: received, checked, unavailable, or
skipped. Keep these evidence types separate:

1. Website and returned-HTML observations.
2. Supplied Search Console, analytics, or third-party data.
3. Dated AI-answer samples.
4. Analyst hypotheses.

Do not describe estimated third-party traffic as measured performance. Do not
describe a small prompt sample as stable market share.

## Review each priority page

Check:

- HTTP availability, redirects, robots rules, restrictive meta directives,
  canonical URL, returned HTML, structured data, and heading structure.
- A direct explanation near the beginning.
- Sections that answer real audience questions and stand alone when quoted.
- Specific entities, dates, examples, quantities, and attributed claims.
- Relevant organization or author identity, expertise, limitations, and
  tradeoffs.
- A clear relationship between the page, audience problem, and offer.

Flag unsupported claims, doorway pages, keyword stuffing, hidden
model-targeted instructions, and mass-produced near-duplicates. Ordinary
collapsed navigation or accessibility text is not prompt injection.

## Deliverable

Return:

1. Scope, business goal, audit date, and evidence inventory.
2. Page-level findings with URLs and reproducible evidence.
3. Missing evidence and conclusions that cannot yet be supported.
4. A priority table with **Now**, **Next**, and **Later**, including affected
   pages, expected mechanism, owner, effort, and validation method.
5. A 30-day plan limited to work supported by the findings.

Priority definitions:

- **Now:** blocks access, accuracy, understanding, or trust on an important page.
- **Next:** strengthens evidence, structure, question coverage, or attribution.
- **Later:** a useful experiment with weaker evidence or higher effort.

Ask before accessing private accounts, changing a website, publishing copy, or
spending money.

## Anchor prompt

> Audit these priority pages for AI search visibility and give me an evidence-backed 30-day plan.

## Done when

- Domain, audience, questions, URLs, sources, and date are recorded.
- Findings and hypotheses are visibly separate.
- Every recommendation links to evidence and a validation method.
- Missing data and tool limitations are explicit.
- No outcome guarantee or unapproved external action appears.
