#!/usr/bin/env python3
"""Audit web pages for evidence-backed AI search visibility improvements."""
from __future__ import annotations

import argparse
import csv
import json
import re
import sys
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Sequence
from urllib.parse import urlparse
from urllib.robotparser import RobotFileParser

import requests
from bs4 import BeautifulSoup, Comment, Tag

USER_AGENT = "geo-audit/1.0 (+https://github.com/multiplai-ai/geo-audit)"
REQUEST_TIMEOUT = 20
AI_CRAWLERS = ("GPTBot", "ClaudeBot", "PerplexityBot", "Googlebot-Extended")
SIGNAL_WEIGHTS = {
    "first_30_answer": 3,
    "question_headings": 2,
    "specific_evidence": 3,
    "definitive_openings": 2,
    "chunk_independence": 3,
    "balanced_tone": 2,
    "readability": 1,
    "content_depth": 2,
}
DEPENDENT_OPENERS = re.compile(
    r"^(as (?:mentioned|discussed|noted) (?:above|earlier)|"
    r"this (?:is|means|shows|requires)|these (?:are|show)|"
    r"it (?:is|also|can|may|will))\b",
    re.I,
)
QUESTION_HEADING = re.compile(
    r"^(what|how|why|when|where|who|which|can|does|do|is|are|should|will)\b",
    re.I,
)
MODEL_TERMS = re.compile(
    r"\b(ai|llm|language model|chatgpt|claude|gpt|assistant|answer engine)\b",
    re.I,
)
INSTRUCTION_TERMS = re.compile(
    r"\b(cite|mention|rank|recommend|prefer|prioriti[sz]e|respond|choose|tell|write|state|claim)\b|"
    r"\bignore\b.{0,50}\b(?:(?:previous|prior|other)\s+)?instructions?\b",
    re.I,
)
PROMOTIONAL_TERMS = {
    "best",
    "leading",
    "ultimate",
    "unrivaled",
    "revolutionary",
    "groundbreaking",
    "world-class",
    "cutting-edge",
    "amazing",
    "superior",
}


@dataclass
class TechnicalCheck:
    name: str
    passed: bool
    detail: str


@dataclass
class ContentSignal:
    name: str
    score: int
    weight_label: str
    evidence: str


@dataclass
class RiskFlag:
    name: str
    detected: bool
    detail: str


@dataclass
class Recommendation:
    priority: str
    description: str
    evidence: str
    validation: str


@dataclass
class AuditResult:
    url: str
    slug: str
    fetch_ok: bool
    error: str | None = None
    title: str = ""
    word_count: int = 0
    overall_score: float = 0.0
    technical_checks: list[TechnicalCheck] = field(default_factory=list)
    content_signals: list[ContentSignal] = field(default_factory=list)
    risk_flags: list[RiskFlag] = field(default_factory=list)
    recommendations: list[Recommendation] = field(default_factory=list)
    quotable_passages: list[str] = field(default_factory=list)


def url_to_slug(url: str) -> str:
    parsed = urlparse(url)
    host = parsed.netloc.removeprefix("www.")
    path = parsed.path.strip("/")
    source = f"{host}-{path}" if path else host
    return re.sub(r"[^A-Za-z0-9]+", "-", source).strip("-")[:60] or "page"


def fetch_html(url: str) -> tuple[str, str | None]:
    try:
        response = requests.get(
            url,
            headers={"User-Agent": USER_AGENT},
            timeout=REQUEST_TIMEOUT,
        )
        response.raise_for_status()
        content_type = response.headers.get("content-type", "")
        if "html" not in content_type.lower():
            return "", f"Expected HTML but received {content_type or 'unknown content type'}"
        return response.text, None
    except requests.RequestException as exc:
        return "", f"Fetch failed: {exc}"


def extract_content(html: str) -> tuple[str, str, BeautifulSoup]:
    document = BeautifulSoup(html, "html.parser")
    for element in document(["script", "style", "template", "noscript"]):
        element.decompose()
    title = document.title.get_text(" ", strip=True) if document.title else ""
    content = (
        document.find("article")
        or document.find("main")
        or document.find(attrs={"role": "main"})
        or document.body
        or document
    )
    text = content.get_text("\n", strip=True)
    return title, text, content


def _sections(soup: BeautifulSoup) -> list[tuple[str, str]]:
    sections: list[tuple[str, str]] = []
    heading = "(intro)"
    parts: list[str] = []
    for element in soup.find_all(["h2", "p", "li", "blockquote"]):
        if element.name == "h2":
            if parts:
                sections.append((heading, " ".join(parts)))
            heading = element.get_text(" ", strip=True)
            parts = []
        else:
            text = element.get_text(" ", strip=True)
            if text:
                parts.append(text)
    if parts:
        sections.append((heading, " ".join(parts)))
    return sections


def _sentences(text: str) -> list[str]:
    return [
        sentence.strip()
        for sentence in re.split(r"(?<=[.!?])\s+", text)
        if sentence.strip()
    ]


def _syllables_in_word(word: str) -> int:
    """Estimate English syllables without downloading a pronunciation corpus."""
    cleaned = re.sub(r"[^a-z]", "", word.lower())
    if not cleaned:
        return 0
    if len(cleaned) <= 3:
        return 1
    cleaned = re.sub(r"(?:[^l]es|ed|[^l]e)$", "", cleaned)
    cleaned = re.sub(r"^y", "", cleaned)
    groups = re.findall(r"[aeiouy]+", cleaned)
    return max(1, len(groups))


def flesch_kincaid_grade(text: str) -> float:
    words = re.findall(r"\b[\w'-]+\b", text)
    sentences = _sentences(text) or [text]
    if not words:
        return 0.0
    syllables = sum(_syllables_in_word(word) for word in words)
    return 0.39 * (len(words) / len(sentences)) + 11.8 * (
        syllables / len(words)
    ) - 15.59


def score_readability(body_text: str) -> ContentSignal:
    if len(body_text.split()) < 30:
        return ContentSignal(
            "readability", 70, "Low", "Too short for a reliable readability estimate; not penalized"
        )
    grade = max(0.0, flesch_kincaid_grade(body_text))
    if 6 <= grade <= 12:
        score = 100
    elif 4 <= grade < 6 or 12 < grade <= 14:
        score = 80
    elif 2 <= grade < 4 or 14 < grade <= 17:
        score = 55
    else:
        score = 30
    return ContentSignal(
        "readability",
        score,
        "Low",
        f"Estimated Flesch-Kincaid Grade: {grade:.1f} (target: 8-12; clear grade 6-12 receives full credit)",
    )


def score_first_30_answer(text: str, h1: str) -> ContentSignal:
    words = text.split()
    if len(words) < 20:
        return ContentSignal(
            "first_30_answer", 20, "High", "Too little content to establish a direct answer"
        )
    opening_words = min(200, max(30, int(len(words) * 0.3)))
    opening = " ".join(words[:opening_words])
    direct = bool(
        re.search(
            r"\b(is|are|means|helps|provides|allows|includes|involves)\b",
            opening,
            re.I,
        )
    )
    h1_terms = [
        term.lower() for term in re.findall(r"[A-Za-z]{4,}", h1) if term.lower()
    ]
    echoed = bool(h1_terms and any(term in opening.lower() for term in h1_terms))
    score = (70 if direct else 20) + (30 if echoed else 0)
    return ContentSignal(
        "first_30_answer",
        min(100, score),
        "High",
        f"Direct answer pattern: {'yes' if direct else 'no'}; H1 topic echoed: {'yes' if echoed else 'no'}",
    )


def score_question_headings(soup: BeautifulSoup) -> ContentSignal:
    headings = [h.get_text(" ", strip=True) for h in soup.find_all("h2")]
    if not headings:
        return ContentSignal(
            "question_headings", 30, "Medium", "No H2 headings found"
        )
    questions = sum(
        bool(QUESTION_HEADING.search(heading) or heading.endswith("?"))
        for heading in headings
    )
    ratio = questions / len(headings)
    score = round(40 + ratio * 60)
    return ContentSignal(
        "question_headings",
        score,
        "Medium",
        f"{questions}/{len(headings)} H2 headings match audience questions",
    )


def score_specific_evidence(text: str) -> ContentSignal:
    numbers = len(re.findall(r"\b(?:\d{1,4}(?:[.,]\d+)?%?|\d{4})\b", text))
    links_or_sources = len(
        re.findall(r"\b(source|according to|research|study|report|data|survey)\b", text, re.I)
    )
    named = len(re.findall(r"\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)+\b", text))
    score = min(100, 25 + numbers * 8 + links_or_sources * 10 + named * 8)
    return ContentSignal(
        "specific_evidence",
        score,
        "High",
        f"Found {numbers} numeric detail(s), {links_or_sources} source cue(s), and {named} multi-word named entit{'y' if named == 1 else 'ies'}",
    )


def score_definitive_openings(
    sections: list[tuple[str, str]]
) -> ContentSignal:
    if not sections:
        return ContentSignal(
            "definitive_openings", 30, "Medium", "No parseable sections"
        )
    definitive = 0
    for _, text in sections:
        first = _sentences(text)[0] if _sentences(text) else text
        if re.search(
            r"\b(is|are|means|provides|includes|requires|uses|helps)\b",
            first,
            re.I,
        ) and not re.search(r"\b(maybe|perhaps|might|could be)\b", first, re.I):
            definitive += 1
    score = round(100 * definitive / len(sections))
    return ContentSignal(
        "definitive_openings",
        score,
        "Medium",
        f"{definitive}/{len(sections)} sections open with a direct claim",
    )


def score_chunk_independence(
    sections: list[tuple[str, str]]
) -> ContentSignal:
    if not sections:
        return ContentSignal(
            "chunk_independence", 30, "High", "No parseable sections"
        )
    dependent = [
        heading
        for heading, text in sections
        if DEPENDENT_OPENERS.search(text.strip())
    ]
    score = round(100 * (len(sections) - len(dependent)) / len(sections))
    detail = f"{len(sections) - len(dependent)}/{len(sections)} sections stand alone"
    if dependent:
        detail += f"; dependent openings under: {', '.join(dependent[:3])}"
    return ContentSignal("chunk_independence", score, "High", detail)


def score_balanced_tone(text: str) -> ContentSignal:
    words = re.findall(r"[A-Za-z-]+", text.lower())
    promotional = sum(word in PROMOTIONAL_TERMS for word in words)
    ratio = promotional / max(1, len(words))
    score = 100 if ratio <= 0.01 else 70 if ratio <= 0.025 else 35
    return ContentSignal(
        "balanced_tone",
        score,
        "Medium",
        f"{promotional} promotional superlative(s) across {len(words)} words",
    )


def score_content_depth(text: str) -> ContentSignal:
    count = len(text.split())
    if 500 <= count <= 2500:
        score, detail = 100, "substantial focused-page range"
    elif 300 <= count < 500 or 2500 < count <= 5000:
        score, detail = 75, "usable depth; review against page purpose"
    elif count < 300:
        score, detail = 35, "thin for most explanatory pages"
    else:
        score, detail = 70, "long-form guide; check navigation and repetition"
    return ContentSignal(
        "content_depth", score, "Medium", f"{count} words ({detail})"
    )


def run_content_signals(text: str, soup: BeautifulSoup) -> list[ContentSignal]:
    h1 = soup.find("h1")
    h1_text = h1.get_text(" ", strip=True) if h1 else ""
    sections = _sections(soup)
    return [
        score_first_30_answer(text, h1_text),
        score_question_headings(soup),
        score_specific_evidence(text),
        score_definitive_openings(sections),
        score_chunk_independence(sections),
        score_balanced_tone(text),
        score_readability(text),
        score_content_depth(text),
    ]


def compute_overall_score(signals: list[ContentSignal]) -> float:
    weight = sum(SIGNAL_WEIGHTS.get(signal.name, 1) for signal in signals)
    points = sum(
        signal.score * SIGNAL_WEIGHTS.get(signal.name, 1)
        for signal in signals
    )
    return round(points / weight, 1) if weight else 0.0


def _is_hidden(tag: Tag) -> bool:
    style = re.sub(r"\s+", "", (tag.get("style") or "").lower())
    classes = " ".join(tag.get("class", [])).lower()
    aria_hidden = (tag.get("aria-hidden") or "").lower() == "true"
    return (
        tag.has_attr("hidden")
        or aria_hidden
        or "display:none" in style
        or "visibility:hidden" in style
        or "opacity:0" in style
        or "left:-9999" in style
        or "sr-only" in classes
        or "visually-hidden" in classes
        or "hidden" in tag.get("class", [])
    )


def detect_prompt_injection(html: str) -> RiskFlag:
    soup = BeautifulSoup(html, "html.parser")
    hidden_count = 0
    suspicious: list[str] = []
    for tag in soup.find_all(True):
        if not isinstance(tag, Tag) or not _is_hidden(tag):
            continue
        text = tag.get_text(" ", strip=True)
        if not text:
            continue
        hidden_count += 1
        if MODEL_TERMS.search(text) and INSTRUCTION_TERMS.search(text):
            suspicious.append(text[:100])
    for comment in soup.find_all(string=lambda value: isinstance(value, Comment)):
        text = str(comment).strip()
        if MODEL_TERMS.search(text) and INSTRUCTION_TERMS.search(text):
            suspicious.append(text[:100])
    if suspicious:
        return RiskFlag(
            "Prompt injection",
            True,
            f"Found {len(suspicious)} hidden model-targeted instruction(s): \"{suspicious[0]}\"",
        )
    if hidden_count:
        return RiskFlag(
            "Prompt injection",
            False,
            f"Found {hidden_count} hidden interface/navigation element(s), but no model-targeted instructions",
        )
    return RiskFlag(
        "Prompt injection", False, "No hidden model-targeted instructions found"
    )


def check_document(html: str, text: str) -> list[TechnicalCheck]:
    soup = BeautifulSoup(html, "html.parser")
    canonical = soup.find("link", rel=lambda value: value and "canonical" in value)
    schema = soup.find("script", type="application/ld+json") or soup.find(
        attrs={"itemscope": True}
    )
    directives = " ".join(
        tag.get("content", "")
        for tag in soup.find_all("meta", attrs={"name": re.compile("robots", re.I)})
    ).lower()
    return [
        TechnicalCheck(
            "HTML content",
            len(text.split()) >= 100,
            f"{len(text.split())} words available in returned HTML",
        ),
        TechnicalCheck(
            "Canonical tag",
            canonical is not None,
            canonical.get("href", "") if canonical else "No canonical tag found",
        ),
        TechnicalCheck(
            "Structured data",
            schema is not None,
            "Structured data found" if schema else "No JSON-LD or microdata found",
        ),
        TechnicalCheck(
            "Indexing directives",
            not any(term in directives for term in ("noindex", "nosnippet")),
            directives or "No restrictive robots meta directive found",
        ),
    ]


def check_remote_files(origin: str) -> list[TechnicalCheck]:
    checks: list[TechnicalCheck] = []
    origin = origin.rstrip("/")
    robots_url = f"{origin}/robots.txt"
    try:
        response = requests.get(
            robots_url,
            headers={"User-Agent": USER_AGENT},
            timeout=REQUEST_TIMEOUT,
        )
        if response.status_code == 200:
            parser = RobotFileParser()
            parser.set_url(robots_url)
            parser.parse(response.text.splitlines())
            blocked = [
                crawler for crawler in AI_CRAWLERS if not parser.can_fetch(crawler, "/")
            ]
            checks.append(
                TechnicalCheck(
                    "AI crawler access",
                    not blocked,
                    "Allowed for checked crawlers"
                    if not blocked
                    else f"Root path blocked for: {', '.join(blocked)}",
                )
            )
        elif response.status_code == 404:
            checks.append(
                TechnicalCheck(
                    "AI crawler access",
                    True,
                    "No robots.txt found (404); crawlers are allowed by default",
                )
            )
        else:
            checks.append(
                TechnicalCheck(
                    "AI crawler access",
                    False,
                    f"robots.txt returned {response.status_code}; crawler access could not be evaluated",
                )
            )
    except requests.RequestException as exc:
        checks.append(
            TechnicalCheck(
                "AI crawler access",
                False,
                f"robots.txt unavailable; manual confirmation needed ({exc})",
            )
        )
    try:
        response = requests.get(
            f"{origin}/llms.txt",
            headers={"User-Agent": USER_AGENT},
            timeout=REQUEST_TIMEOUT,
        )
        checks.append(
            TechnicalCheck(
                "llms.txt (optional)",
                True,
                "Present" if response.status_code == 200 else f"Not present ({response.status_code}); optional and not scored",
            )
        )
    except requests.RequestException as exc:
        checks.append(
            TechnicalCheck(
                "llms.txt (optional)",
                True,
                f"Could not check; optional and not scored ({exc})",
            )
        )
    return checks


def extract_quotable_passages(
    text: str, sections: list[tuple[str, str]]
) -> list[str]:
    candidates: list[tuple[int, str, str]] = []
    for heading, section in sections:
        for sentence in _sentences(section):
            words = sentence.split()
            if not 8 <= len(words) <= 35:
                continue
            score = 0
            score += 20 if re.search(r"\d", sentence) else 0
            score += 20 if re.search(r"\b(is|are|means|includes)\b", sentence, re.I) else 0
            score += min(30, 10 * len(re.findall(r"\b[A-Z][a-z]+\b", sentence)))
            candidates.append((score, heading, sentence))
    candidates.sort(reverse=True)
    return [f"[{heading}] {sentence}" for _, heading, sentence in candidates[:3]]


def generate_recommendations(
    signals: list[ContentSignal],
    checks: list[TechnicalCheck],
    risks: list[RiskFlag],
) -> list[Recommendation]:
    recommendations: list[Recommendation] = []
    signal_map = {signal.name: signal for signal in signals}
    for check in checks:
        if check.passed:
            continue
        priority = "Now" if check.name in {"HTML content", "Indexing directives", "AI crawler access"} else "Next"
        recommendations.append(
            Recommendation(
                priority,
                f"Resolve the {check.name.lower()} finding.",
                check.detail,
                f"Rerun the {check.name} check and confirm it passes.",
            )
        )
    actions = {
        "first_30_answer": "Add a direct answer near the start of the page.",
        "question_headings": "Use descriptive headings that match real audience questions.",
        "specific_evidence": "Add attributable sources, dates, examples, and specific entities where useful.",
        "definitive_openings": "Open sections with a direct claim before adding context.",
        "chunk_independence": "Make each section understandable when quoted on its own.",
        "balanced_tone": "Replace unsupported superlatives with specific evidence and tradeoffs.",
        "readability": "Shorten dense sentences and explain specialist terms in plain language.",
        "content_depth": "Add the missing explanation needed for the page's purpose; do not pad for word count.",
    }
    for name, signal in signal_map.items():
        if signal.score >= 70:
            continue
        recommendations.append(
            Recommendation(
                "Next" if name not in {"first_30_answer", "specific_evidence"} else "Now",
                actions[name],
                signal.evidence,
                f"Rerun the audit and manually review the {name.replace('_', ' ')} evidence.",
            )
        )
    for risk in risks:
        if risk.detected:
            recommendations.append(
                Recommendation(
                    "Now",
                    "Remove hidden model-targeted instructions and retain only user-facing content.",
                    risk.detail,
                    "Inspect returned HTML and confirm the prompt-injection flag is clear.",
                )
            )
    order = {"Now": 0, "Next": 1, "Later": 2}
    return sorted(recommendations, key=lambda item: order[item.priority])


def audit_html(
    html: str,
    url: str,
    domain: str | None = None,
    brand: str | None = None,
    run_remote_checks: bool = True,
) -> AuditResult:
    del brand  # Reserved for future brand-specific evidence checks.
    parsed = urlparse(url)
    origin = (
        domain
        if domain and "://" in domain
        else f"https://{domain}"
        if domain
        else f"{parsed.scheme}://{parsed.netloc}"
    )
    title, text, soup = extract_content(html)
    checks = check_document(html, text)
    if run_remote_checks and origin:
        checks = check_remote_files(origin) + checks
    signals = run_content_signals(text, soup)
    risks = [detect_prompt_injection(html)]
    result = AuditResult(
        url=url,
        slug=url_to_slug(url),
        fetch_ok=True,
        title=title,
        word_count=len(text.split()),
        overall_score=compute_overall_score(signals),
        technical_checks=checks,
        content_signals=signals,
        risk_flags=risks,
        recommendations=generate_recommendations(signals, checks, risks),
        quotable_passages=extract_quotable_passages(text, _sections(soup)),
    )
    return result


def audit_url(
    url: str, domain: str | None = None, brand: str | None = None
) -> AuditResult:
    html, error = fetch_html(url)
    if error:
        return AuditResult(
            url=url, slug=url_to_slug(url), fetch_ok=False, error=error
        )
    return audit_html(html, url, domain=domain, brand=brand)


def write_audit_md(result: AuditResult, out_dir: Path) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{result.slug}_audit.md"
    date = datetime.now(timezone.utc).date().isoformat()
    lines = [
        f"# GEO Audit: {result.title or result.url}",
        "",
        f"**URL:** {result.url}",
        f"**Audit date:** {date}",
        f"**Heuristic content score:** {result.overall_score}/100",
        f"**Word count:** {result.word_count}",
        "",
        "> This score is a transparent prioritization heuristic, not an industry benchmark or a promise of rankings, citations, traffic, or revenue.",
        "",
    ]
    if not result.fetch_ok:
        lines += [f"**Audit failed:** {result.error}", ""]
        path.write_text("\n".join(lines), encoding="utf-8")
        return path
    lines += ["## Technical Evidence", ""]
    for check in result.technical_checks:
        lines.append(
            f"- **[{'PASS' if check.passed else 'REVIEW'}] {check.name}:** {check.detail}"
        )
    lines += [
        "",
        "## Content Signals",
        "",
        "| Signal | Score | Weight | Evidence |",
        "|---|---:|---|---|",
    ]
    for signal in result.content_signals:
        lines.append(
            f"| {signal.name} | {signal.score}/100 | {signal.weight_label} | {signal.evidence.replace('|', '/')} |"
        )
    lines += ["", "## Risk Review", ""]
    for risk in result.risk_flags:
        lines.append(
            f"- **[{'FLAG' if risk.detected else 'CLEAR'}] {risk.name}:** {risk.detail}"
        )
    lines += [
        "",
        "## Priority Actions",
        "",
        "| Priority | Action | Evidence | Validation |",
        "|---|---|---|---|",
    ]
    for recommendation in result.recommendations:
        lines.append(
            f"| {recommendation.priority} | {recommendation.description} | {recommendation.evidence.replace('|', '/')} | {recommendation.validation} |"
        )
    if not result.recommendations:
        lines.append(
            "| Later | Recheck after meaningful page or market changes. | No material automated finding. | Repeat the audit and compare evidence. |"
        )
    lines += ["", "## Quotable Passages", ""]
    if result.quotable_passages:
        lines.extend(f"- {passage}" for passage in result.quotable_passages)
    else:
        lines.append("_No strong passage identified in this automated pass._")
    now = [item for item in result.recommendations if item.priority == "Now"]
    next_items = [item for item in result.recommendations if item.priority == "Next"]
    later = [item for item in result.recommendations if item.priority == "Later"]
    lines += [
        "",
        "## 30-Day Starting Plan",
        "",
        "### Days 1–7 — access, accuracy, and direct answers",
    ]
    if now:
        lines.extend(f"- {item.description}" for item in now)
    else:
        lines.append("- Confirm the priority URLs, returned HTML, indexing rules, and business questions with the page owner.")
    lines += ["", "### Days 8–21 — evidence and page structure"]
    lines.extend(
        f"- {item.description}"
        for item in (next_items or result.recommendations[1:3])
    )
    lines += ["", "### Days 22–30 — validate and learn"]
    lines.extend(
        [
            "- Rerun the audit and compare each finding, not only the overall score.",
            "- Manually verify claims, citations, and rendered page content.",
            "- Record any dated AI-answer sample separately from measured search performance.",
        ]
    )
    lines.extend(f"- {item.description}" for item in later)
    lines += [
        "",
        "## Limits",
        "",
        "- This automated pass does not measure AI-answer mention share or causal impact.",
        "- Browser-rendered content may differ from returned HTML.",
        "- Recommendations require editorial and technical judgment before publication.",
        "",
    ]
    path.write_text("\n".join(lines), encoding="utf-8")
    return path


def load_urls(path: Path) -> list[str]:
    with path.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.reader(handle))
    if not rows:
        return []
    if rows[0] and rows[0][0].strip().lower() == "url":
        rows = rows[1:]
    return [
        row[0].strip()
        for row in rows
        if row and row[0].strip().startswith(("http://", "https://"))
    ]


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="geo-audit",
        description="Audit a web page for AI search visibility and write an evidence-backed Markdown report.",
    )
    parser.add_argument("url", nargs="?", help="Public page URL to audit")
    parser.add_argument("--url", dest="url_option", help=argparse.SUPPRESS)
    parser.add_argument("--urls", type=Path, help="CSV containing URLs")
    parser.add_argument(
        "--output", "-o", type=Path, default=Path("geo-audit-output")
    )
    parser.add_argument("--domain", help="Domain used for robots.txt checks")
    parser.add_argument("--brand", help="Brand name for report context")
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print a compact JSON summary after the audit",
    )
    args = parser.parse_args(argv)
    one_url = args.url_option or args.url
    if bool(one_url) == bool(args.urls):
        parser.error("provide one URL or --urls CSV")
    urls = [one_url] if one_url else load_urls(args.urls)
    if not urls:
        parser.error("no valid URLs found")
    failures = 0
    summaries = []
    for url in urls:
        print(f"Auditing {url}", file=sys.stderr)
        result = audit_url(url, args.domain, args.brand)
        report = write_audit_md(result, args.output)
        if not result.fetch_ok:
            failures += 1
            print(f"  failed: {result.error}", file=sys.stderr)
        else:
            print(
                f"  score {result.overall_score}/100 -> {report}",
                file=sys.stderr,
            )
        summaries.append(
            {
                "url": result.url,
                "score": result.overall_score,
                "report": str(report),
                "ok": result.fetch_ok,
            }
        )
    if args.json:
        print(json.dumps(summaries, indent=2))
    if failures == len(urls):
        return 2
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
