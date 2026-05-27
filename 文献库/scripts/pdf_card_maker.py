from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

try:
    import fitz  # PyMuPDF
except Exception:  # pragma: no cover - handled at runtime
    fitz = None

try:
    import common as paper_common
except Exception:  # pragma: no cover - optional paper-wiki helpers
    paper_common = None


TAG_DIMENSIONS = [
    "task",
    "method",
    "dataset",
    "domain",
    "signal",
    "application",
    "metric",
    "custom",
]

ONLINE_CACHE = ROOT / "workspace" / "cache" / "pdf_card_metadata_cache.json"

DOI_JOURNAL_PREFIXES = {
    "10.1016/j.seppur": "Separation and Purification Technology",
    "10.1016/j.cej": "Chemical Engineering Journal",
    "10.1021/acs.iecr": "Industrial & Engineering Chemistry Research",
    "10.1002/aic": "AIChE Journal",
    "10.1016/j.ces": "Chemical Engineering Science",
    "10.1016/j.cherd": "Chemical Engineering Research and Design",
    "10.1016/j.jclepro": "Journal of Cleaner Production",
    "10.1016/j.energy": "Energy",
    "10.1016/j.enconman": "Energy Conversion and Management",
    "10.1016/j.fuel": "Fuel",
    "10.1016/j.apenergy": "Applied Energy",
    "10.1016/j.micromeso": "Microporous and Mesoporous Materials",
    "10.1016/j.carbon": "Carbon",
    "10.1016/j.memsci": "Journal of Membrane Science",
    "10.1016/j.ijhydene": "International Journal of Hydrogen Energy",
    "10.1016/j.renene": "Renewable Energy",
    "10.1016/j.heliyon": "Heliyon",
    "10.1016/j.jgsce": "Gas Science and Engineering",
    "10.1016/j.jngse": "Journal of Natural Gas Science and Engineering",
    "10.1016/j.cjche": "Chinese Journal of Chemical Engineering",
    "10.1016/j.matpr": "Materials Today: Proceedings",
    "10.3303/cet": "Chemical Engineering Transactions",
    "10.11949/j.issn.0438-1157": "CIESC Journal",
}

ANALYSIS_TYPE_RULES = [
    ("过程模拟类", r"\b(simulat(?:e|ion|ed)|model(?:ing|ling)?|numerical|Aspen Adsorption|Aspen HYSYS|HYSYS|flowsheet|dynamic model|steady-state)\b"),
    ("系统集成类", r"\b(integrat(?:e|ed|ion)|hybrid|coupl(?:e|ed|ing)|combined|multi-generation|polygeneration|LNG cold energy|ORC|CCHP|LAES|membrane-distillation)\b"),
    ("优化调度类", r"\b(optimi[sz](?:e|ation|ed)|genetic algorithm|multi-objective|RSM|response surface|NSGA|scheduling|dispatch|operating condition|parameter study)\b"),
    ("经济性分析类", r"\b(economic|techno-economic|cost|LCOE|breakeven|break-even|NPV|revenue|payback|capital|operating profit|SHBP)\b"),
    ("材料/吸附剂类", r"\b(adsorbent|adsorption equilibrium|zeolite|activated carbon|carbon molecular sieve|CMS|MOF|ETS-4|LaNi5|isotherm|selectivity)\b"),
    ("实验验证类", r"\b(experiment(?:al)?|breakthrough|apparatus|validated?|validation|cyclic test|pilot|laboratory-scale|measured|campaign)\b"),
]

METHOD_TAG_RULES = [
    ("Aspen/HYSYS流程模拟", r"\b(Aspen Adsorption|Aspen HYSYS|HYSYS)\b"),
    ("动态非等温模型", r"\b(dynamic|non-isothermal|cyclic adsorption|cycle schedule)\b"),
    ("参数敏感性分析", r"\b(parametric study|effect of|influence of|operating conditions?|sensitivity)\b"),
    ("多目标/算法优化", r"\b(multi-objective|genetic algorithm|NSGA|RSM|response surface|optimization)\b"),
    ("技术经济评价", r"\b(techno-economic|economic analysis|LCOE|cost|breakeven|NPV|revenue)\b"),
    ("实验/突破曲线验证", r"\b(breakthrough|experimental|validated?|cyclic test|apparatus)\b"),
    ("混合分离流程设计", r"\b(hybrid|membrane|distillation|cryogenic|integrated|coupled)\b"),
]

HIGHLIGHT_RULES = [
    ("工业场景明确", r"\b(natural gas|LNG|NRU|refiner|industrial|plant|pipeline|fuel cell|low-quality|regasification)\b"),
    ("新流程结构", r"\b(novel|propose[sd]?|new|dual-stage|dual reflux|decoupling|hybrid|integrated|two-stage|cascade)\b"),
    ("性能指标完整", r"\b(purity|recovery|productivity|specific energy|energy consumption|efficiency|LCOE|cost|breakeven)\b"),
    ("对比基准充分", r"\b(compared with|comparison|benchmark|conventional|baseline|other systems|superior)\b"),
    ("实验或数据验证", r"\b(experimental|validated?|breakthrough|cyclic test|measured|laboratory-scale)\b"),
    ("工程经济可行性", r"\b(economic|techno-economic|cost|LCOE|breakeven|profit|industrial applications?)\b"),
]


@dataclass
class ExtractedMetadata:
    title: str
    abstract: str
    keywords: list[str]
    journal: str
    journal_abbr: str
    doi: str
    published_year: int | None
    tags: dict[str, list[str]]
    analysis_types: list[str]
    method_tags: list[str]
    highlight_tags: list[str]
    source: str
    warnings: list[str]


def load_json(path: Path, default: Any) -> Any:
    if not path.exists():
        return default
    try:
        with path.open("r", encoding="utf-8") as handle:
            return json.load(handle)
    except json.JSONDecodeError:
        return default


def write_json(path: Path, payload: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")


def load_config() -> dict[str, Any]:
    return load_json(ROOT / "config.json", {})


def rel(path: Path) -> str:
    return path.resolve().relative_to(ROOT).as_posix()


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def yaml_string(value: Any) -> str:
    if value is None:
        return '""'
    text = str(value).replace("\r", " ").replace("\n", " ")
    text = re.sub(r"\s+", " ", text).strip()
    return json.dumps(text, ensure_ascii=False)


def yaml_int_or_null(value: int | str | None) -> str:
    text = str(value or "").strip()
    return text if re.fullmatch(r"\d+", text) else "null"


def format_yaml_list_field(key: str, values: list[str]) -> str:
    cleaned: list[str] = []
    seen: set[str] = set()
    for value in values:
        item = re.sub(r"\s+", " ", str(value)).strip(" ,;")
        if not item or item in seen:
            continue
        seen.add(item)
        cleaned.append(item)
    if not cleaned:
        return f"{key}: []"
    lines = [f"{key}:"]
    lines.extend(f"  - {yaml_string(value)}" for value in cleaned)
    return "\n".join(lines)


def clean_title_from_filename(path: Path) -> str:
    stem = path.stem.strip()
    stem = re.sub(r"^1-s2\.0-[A-Za-z0-9]+-main$", "", stem).strip()
    stem = re.sub(r"[_\-]+", " ", stem)
    stem = re.sub(r"\s+", " ", stem).strip()
    stem = re.sub(r"\s*的全文翻译(?:\(\d+\))?$", "", stem).strip()
    stem = re.sub(r"\s*\(\d+\)$", "", stem).strip()
    if not stem:
        stem = path.stem.strip()
    return stem


def clean_text(value: str) -> str:
    value = value.replace("\u00ad\n", "")
    value = re.sub(r"([A-Za-z])-\n([A-Za-z])", r"\1\2", value)
    value = value.replace("\r", "\n")
    value = re.sub(r"[ \t]+", " ", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def clean_paragraph(value: str, limit: int = 3500) -> str:
    value = clean_text(value)
    value = re.sub(r"\s*\n\s*", " ", value)
    value = re.sub(r"\s+", " ", value).strip()
    return value[:limit].rstrip()


def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^0-9a-zA-Z\u4e00-\u9fff]+", "-", text)
    text = re.sub(r"-+", "-", text).strip("-")
    return text[:90] or "paper"


def infer_year(text: str) -> int | None:
    years = [int(item) for item in re.findall(r"\b(?:19|20)\d{2}\b", text)]
    sensible = [year for year in years if 1950 <= year <= datetime.now().year + 1]
    return sensible[0] if sensible else None


def infer_doi(text: str) -> str:
    text = text.replace("https://doi.org/", "")
    match = re.search(r"\b10\.\d{4,9}/[-._;()/:A-Za-z0-9]+", text)
    return match.group(0).rstrip(".,;:)") if match else ""


def load_keyword_rules() -> list[dict[str, str]]:
    config = load_config()
    rules_path = ROOT / config.get("tagging", {}).get("keyword_rules_path", "schema/keyword_rules.json")
    payload = load_json(rules_path, {"rules": []})
    rules = payload.get("rules", [])
    return rules if isinstance(rules, list) else []


def load_journal_aliases() -> dict[str, str]:
    config = load_config()
    alias_path = ROOT / config.get("journal", {}).get("aliases_path", "schema/journal_aliases.json")
    raw = load_json(alias_path, {})
    return {str(name): str(abbr) for name, abbr in raw.items()}


def journal_abbr_from_name(journal: str) -> str:
    if not journal:
        return ""
    config = load_config()
    if paper_common is not None:
        try:
            return str(paper_common.journal_abbr_from_name(journal, config))
        except Exception:
            pass
    aliases = load_journal_aliases()
    for name, abbr in aliases.items():
        if name.casefold() == journal.casefold():
            return abbr
    tokens = re.findall(r"[A-Za-z0-9]+", journal)
    if not tokens:
        return ""
    return "".join(token[0].upper() for token in tokens if token.lower() not in {"of", "and", "the", "for"})


def infer_journal_from_doi(doi: str) -> str:
    normalized = doi.lower().strip()
    normalized = re.sub(r"^https?://(?:dx\.)?doi\.org/", "", normalized)
    for prefix, journal in DOI_JOURNAL_PREFIXES.items():
        if normalized.startswith(prefix):
            return journal
    return ""


def infer_journal_from_title_prefix(title: str) -> tuple[str, str]:
    cleaned = re.sub(r"\s+", " ", title or "").strip()
    aliases = load_journal_aliases()
    for journal in sorted(aliases, key=len, reverse=True):
        if len(re.findall(r"[A-Za-z0-9]+", journal)) <= 1:
            continue
        pattern = re.compile(rf"^{re.escape(journal)}\s+(.+)$", re.I)
        match = pattern.match(cleaned)
        if match and len(match.group(1).strip()) >= 8:
            return journal, match.group(1).strip()
    return "", cleaned


def initial_tags(search_text: str, rules: list[dict[str, str]]) -> dict[str, list[str]]:
    tags: dict[str, list[str]] = {dimension: [] for dimension in TAG_DIMENSIONS}
    for rule in rules:
        pattern = str(rule.get("pattern", ""))
        tag = str(rule.get("tag", ""))
        dimension = str(rule.get("dimension", ""))
        if not pattern or not tag or dimension not in tags:
            continue
        try:
            matched = re.search(pattern, search_text, re.IGNORECASE)
        except re.error:
            continue
        if matched and tag not in tags[dimension]:
            tags[dimension].append(tag)
    return tags


def infer_rule_tags(search_text: str, rules: list[tuple[str, str]]) -> list[str]:
    found: list[str] = []
    for label, pattern in rules:
        try:
            matched = re.search(pattern, search_text, re.I)
        except re.error:
            matched = None
        if matched and label not in found:
            found.append(label)
    return found


def infer_acceptance_analysis(search_text: str) -> tuple[list[str], list[str], list[str]]:
    normalized = re.sub(r"\s+", " ", search_text)
    analysis_types = infer_rule_tags(normalized, ANALYSIS_TYPE_RULES)
    method_tags = infer_rule_tags(normalized, METHOD_TAG_RULES)
    highlight_tags = infer_rule_tags(normalized, HIGHLIGHT_RULES)
    return analysis_types, method_tags, highlight_tags


def bullet_block(values: list[str], fallback: str = "<!-- Not inferred -->") -> str:
    cleaned = merge_lists([], values)
    if not cleaned:
        return fallback
    return "\n".join(f"- {value}" for value in cleaned)


def plausible_title(value: str, pdf_path: Path) -> bool:
    value = re.sub(r"\s+", " ", value or "").strip()
    if len(value) < 8 or len(value) > 260:
        return False
    lowered = value.casefold()
    bad = [
        "untitled",
        "microsoft word",
        "elsevier",
        "sciencedirect",
        "abstract",
        "article info",
        "contents lists available",
        pdf_path.name.casefold(),
    ]
    return not any(item in lowered for item in bad)


def line_objects_from_first_page(pdf_path: Path) -> tuple[dict[str, Any], list[str], list[dict[str, Any]], list[str]]:
    if fitz is None:
        return {}, [], [], ["PyMuPDF is not installed."]
    warnings: list[str] = []
    metadata: dict[str, Any] = {}
    pages: list[str] = []
    line_objects: list[dict[str, Any]] = []
    image_count = 0
    try:
        doc = fitz.open(pdf_path)
        metadata = dict(doc.metadata or {})
        max_pages = min(doc.page_count, 4)
        for index in range(max_pages):
            page = doc.load_page(index)
            pages.append(page.get_text("text"))
            image_count += len(page.get_images(full=True))
        if doc.page_count:
            first_page = doc.load_page(0)
            page_dict = first_page.get_text("dict")
            for block in page_dict.get("blocks", []):
                if block.get("type") != 0:
                    continue
                for line in block.get("lines", []):
                    spans = line.get("spans", [])
                    text = " ".join(span.get("text", "") for span in spans)
                    text = re.sub(r"\s+", " ", text).strip()
                    if not text:
                        continue
                    size = max((float(span.get("size", 0)) for span in spans), default=0)
                    bbox = line.get("bbox", [0, 0, 0, 0])
                    line_objects.append({"text": text, "size": size, "x": bbox[0], "y": bbox[1]})
        doc.close()
        useful_text = "\n".join(pages)
        useful_text = re.sub(r"版权所有\(c\)国家科技图书文献中心\s*\S*", "", useful_text)
        useful_text = re.sub(r"\s+", "", useful_text)
        if image_count > 0 and len(useful_text) < 220:
            warnings.append("Likely scanned/image-only PDF; OCR is needed for title/abstract extraction.")
    except Exception as exc:
        warnings.append(f"PDF text extraction failed: {exc}")
    return metadata, pages, line_objects, warnings


def is_title_noise(line: str) -> bool:
    lowered = line.casefold()
    if len(line) < 5:
        return True
    if re.fullmatch(r"[a-z]\s+.*", line) and "university" in lowered:
        return True
    noise = [
        "article info",
        "abstract",
        "keywords",
        "received",
        "accepted",
        "available online",
        "contents lists available",
        "journal homepage",
        "sciencedirect",
        "elsevier",
        "copyright",
        "http://",
        "https://",
        "doi:",
    ]
    return any(item in lowered for item in noise)


def extract_title(pdf_path: Path, metadata: dict[str, Any], line_objects: list[dict[str, Any]]) -> str:
    lines = sorted(line_objects, key=lambda item: (item["y"], item["x"]))
    readable = [item for item in lines if not is_title_noise(item["text"])]
    if readable:
        max_size = max(item["size"] for item in readable)
        title_parts: list[str] = []
        for item in readable:
            text = item["text"]
            if item["y"] > 320 and title_parts:
                break
            if item["size"] >= max_size * 0.78 and item["y"] < 260:
                if re.search(r"\b[A-Z][a-z]+,\s+[A-Z]", text) and title_parts:
                    break
                title_parts.append(text)
            elif title_parts:
                break
        title = clean_paragraph(" ".join(title_parts), limit=260)
        if plausible_title(title, pdf_path):
            return strip_journal_prefix(title)

    meta_title = str(metadata.get("title") or "").strip()
    if plausible_title(meta_title, pdf_path):
        return strip_journal_prefix(clean_paragraph(meta_title, limit=260))

    return strip_journal_prefix(clean_title_from_filename(pdf_path))


def strip_journal_prefix(title: str, journal: str = "") -> str:
    """Remove journal names accidentally captured before the actual article title."""
    cleaned = re.sub(r"\s+", " ", title).strip()
    aliases = load_journal_aliases()
    candidates = []
    if journal:
        candidates.append(journal)
    candidates.extend(name for name in sorted(aliases, key=len, reverse=True) if name not in candidates)
    for candidate in candidates:
        if len(candidate) < 8 and not (journal and candidate.casefold() == journal.casefold()):
            continue
        pattern = re.compile(rf"^{re.escape(candidate)}\s+(.+)$", re.I)
        match = pattern.match(cleaned)
        if match:
            return match.group(1).strip()
    return cleaned


def extract_abstract(text: str) -> str:
    if not text:
        return ""
    # Match an Abstract heading only when it owns the line. Elsevier pages often
    # contain "G R A P H I C A L  A B S T R A C T"; a loose substring match there
    # captures the left-column "ARTICLE INFO" block instead of the real abstract.
    label_re = re.compile(
        r"(?im)^\s*(?:A\s*B\s*S\s*T\s*R\s*A\s*C\s*T|Abstract|摘\s*要)\s*[:：]?\s*$"
    )
    stop_re = re.compile(
        r"(?im)^\s*(?:"
        r"K\s*e\s*y\s*w\s*o\s*r\s*d\s*s|Keywords?|关\s*键\s*词|"
        r"1\s*\.?\s*Introduction|Introduction|Nomenclature|"
        r"Graphical abstract|G\s*R\s*A\s*P\s*H\s*I\s*C\s*A\s*L\s+A\s*B\s*S\s*T\s*R\s*A\s*C\s*T|"
        r"https?://|doi\b|Received\b|Available online\b|References\b|"
        r"\d+\.\s+[A-Z][A-Za-z ]{2,60}"
        r")"
    )
    for match in label_re.finditer(text):
        tail = text[match.end():]
        stop = stop_re.search(tail)
        body = tail[: stop.start()] if stop else tail
        body = re.sub(r"^\s*[:：]\s*", "", body)
        abstract = clean_paragraph(body)
        if len(abstract) < 80:
            continue
        if re.fullmatch(r"A\s*R\s*T\s*I\s*C\s*L\s*E\s+I\s*N\s*F\s*O", abstract, flags=re.I):
            continue
        if abstract.lower().startswith(("article info", "keywords")):
            continue
        return abstract
    return ""


def extract_keywords(text: str) -> list[str]:
    label = r"(?:K\s*e\s*y\s*w\s*o\s*r\s*d\s*s|Keywords?|关\s*键\s*词)"
    stop = r"(?:A\s*B\s*S\s*T\s*R\s*A\s*C\s*T|Abstract|摘\s*要|1\s*\.?\s*Introduction|Introduction)"
    match = re.search(label + r"\s*[:：]?\s*\n?(.*?)\n\s*" + stop, text, flags=re.I | re.S)
    if not match:
        return []
    raw = clean_text(match.group(1))
    parts = re.split(r"[;；,，]|\n", raw)
    keywords: list[str] = []
    seen: set[str] = set()
    for part in parts:
        item = re.sub(r"\s+", " ", part).strip(" .;,:，；")
        if not item or len(item) > 90:
            continue
        key = item.casefold()
        if key in seen:
            continue
        seen.add(key)
        keywords.append(item)
    return keywords[:12]


def detect_journal(text: str) -> str:
    aliases = load_journal_aliases()
    compact_text = re.sub(r"\s+", " ", text).casefold()
    for journal in sorted(aliases, key=len, reverse=True):
        # Single-word journal titles such as "Adsorption", "Carbon", "Energy",
        # and "Fuel" are also ordinary technical words. Let online metadata
        # resolve those unless they appear in a stronger bibliographic context.
        if len(re.findall(r"[A-Za-z0-9]+", journal)) <= 1:
            continue
        if journal.casefold() in compact_text:
            return journal
    return ""


def online_lookup(title: str) -> dict[str, Any]:
    if not title or paper_common is None:
        return {}
    cache = load_json(ONLINE_CACHE, {})
    key = re.sub(r"\W+", " ", title).strip().casefold()
    if key in cache:
        return cache[key]

    config = load_config()
    result: dict[str, Any] | None = None
    provider = ""
    try:
        result = paper_common.lookup_crossref_by_title(title, config)
        provider = "crossref" if result else ""
    except Exception:
        result = None
    if not result:
        try:
            result = paper_common.lookup_openalex_by_title(title, config)
            provider = "openalex" if result else ""
        except Exception:
            result = None

    payload = dict(result or {})
    if provider:
        payload["provider"] = provider
    cache[key] = payload
    write_json(ONLINE_CACHE, cache)
    return payload


def extract_pdf_metadata(pdf_path: Path, direction: str, online_metadata: bool) -> ExtractedMetadata:
    rules = load_keyword_rules()
    metadata, pages, line_objects, warnings = line_objects_from_first_page(pdf_path)
    text = clean_text("\n".join(pages))
    title = extract_title(pdf_path, metadata, line_objects)
    abstract = extract_abstract(text)
    keywords = extract_keywords(text)
    doi = infer_doi(text + "\n" + " ".join(str(value) for value in metadata.values()))
    journal = detect_journal(text) or infer_journal_from_doi(doi)
    title_journal, title_without_journal = infer_journal_from_title_prefix(title)
    if title_journal:
        if not journal:
            journal = title_journal
        if journal.casefold() == title_journal.casefold():
            title = title_without_journal
    year = infer_year(str(metadata.get("creationDate") or "") + "\n" + text[:3000])
    doi_year = infer_year(doi)
    if doi_year:
        year = doi_year
    source = "pdf"

    online = {}
    if online_metadata and (not journal or not doi or not year):
        online = online_lookup(title)
        if online:
            source = f"pdf+{online.get('provider', 'online')}"
            title = str(online.get("title") or title)
            journal = str(online.get("journal") or journal)
            doi = str(online.get("doi") or doi)
            online_year = online.get("published_year")
            if online_year:
                try:
                    year = int(online_year)
                except Exception:
                    pass

    if not journal:
        journal = infer_journal_from_doi(doi)
    title = strip_journal_prefix(title, journal)

    journal_abbr = journal_abbr_from_name(journal) if journal else ""
    search_text = "\n".join([title, abstract, " ".join(keywords), text[:3000]])
    tags = initial_tags(search_text, rules)
    analysis_types, method_tags, highlight_tags = infer_acceptance_analysis(search_text)
    if needs_ocr_warning(warnings):
        tags["custom"] = merge_lists(tags.get("custom", []), ["needs OCR"])

    return ExtractedMetadata(
        title=title,
        abstract=abstract,
        keywords=keywords,
        journal=journal,
        journal_abbr=journal_abbr,
        doi=doi,
        published_year=year,
        tags=tags,
        analysis_types=analysis_types,
        method_tags=method_tags,
        highlight_tags=highlight_tags,
        source=source,
        warnings=warnings,
    )


def needs_ocr_warning(warnings: list[str]) -> bool:
    return any("OCR" in warning or "image-only" in warning for warning in warnings)


def split_frontmatter(text: str) -> tuple[str, str] | None:
    match = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.S)
    if not match:
        return None
    return match.group(1), text[match.end():]


def parse_frontmatter(text: str) -> dict[str, Any]:
    split = split_frontmatter(text)
    if not split:
        return {}
    fm_text, _ = split
    fields: dict[str, Any] = {}
    lines = fm_text.splitlines()
    i = 0
    while i < len(lines):
        line = lines[i]
        key_match = re.match(r"^([A-Za-z0-9_-]+):\s*(.*)$", line)
        if not key_match:
            i += 1
            continue
        key, raw_value = key_match.group(1), key_match.group(2).strip()
        if raw_value == "":
            values: list[str] = []
            i += 1
            while i < len(lines) and re.match(r"^\s+-\s+.*$", lines[i]):
                values.append(clean_yaml_scalar(re.sub(r"^\s+-\s+", "", lines[i])))
                i += 1
            fields[key] = values
            continue
        if raw_value == "[]":
            fields[key] = []
        elif raw_value.startswith("[") and raw_value.endswith("]"):
            try:
                parsed = json.loads(raw_value)
                fields[key] = parsed if isinstance(parsed, list) else raw_value
            except Exception:
                fields[key] = raw_value
        else:
            fields[key] = clean_yaml_scalar(raw_value)
        i += 1
    return fields


def clean_yaml_scalar(value: str) -> str:
    value = value.strip()
    if value in {"null", "None"}:
        return ""
    if len(value) >= 2 and value[0] == value[-1] and value[0] in {"'", '"'}:
        return value[1:-1]
    return value


def replace_frontmatter_field(text: str, key: str, rendered_value: str) -> str:
    match = re.match(r"^---\s*\n(.*?)\n---\s*(?:\n|$)", text, re.S)
    if not match:
        return text
    fm_text = match.group(1)
    lines = fm_text.splitlines()
    next_lines: list[str] = []
    replaced = False
    i = 0
    while i < len(lines):
        if re.match(rf"^{re.escape(key)}:\s*.*$", lines[i]):
            next_lines.extend(rendered_value.splitlines())
            replaced = True
            i += 1
            while i < len(lines) and re.match(r"^\s+-\s+.*$", lines[i]):
                i += 1
            continue
        next_lines.append(lines[i])
        i += 1
    if not replaced:
        next_lines.append(rendered_value)
    return text[: match.start(1)] + "\n".join(next_lines).rstrip() + text[match.end(1):]


def value_missing(value: Any) -> bool:
    if value is None:
        return True
    if isinstance(value, list):
        return not value
    text = str(value).strip()
    return text in {"", "[]", "null", "None", '""', "UnknownJournal"}


def parse_list_value(value: Any) -> list[str]:
    if isinstance(value, list):
        return [str(item).strip() for item in value if str(item).strip()]
    if value_missing(value):
        return []
    text = str(value).strip()
    if text.startswith("[") and text.endswith("]"):
        try:
            parsed = json.loads(text)
            if isinstance(parsed, list):
                return [str(item).strip() for item in parsed if str(item).strip()]
        except Exception:
            pass
    return [text]


def merge_lists(left: list[str], right: list[str]) -> list[str]:
    merged: list[str] = []
    seen: set[str] = set()
    for value in [*left, *right]:
        item = re.sub(r"\s+", " ", str(value)).strip()
        if not item or item in seen:
            continue
        seen.add(item)
        merged.append(item)
    return merged


def should_replace_title(existing: Any, extracted: str, pdf_path: Path, journal: str = "") -> bool:
    old = str(existing or "").strip()
    if not old:
        return True
    filename_title = clean_title_from_filename(pdf_path)
    if old == filename_title or old == pdf_path.stem or old.startswith("1-s2.0-"):
        return True
    if len(old) < 18 and len(extracted) > len(old):
        return True
    old_without_prefix = strip_journal_prefix(old, journal)
    if old_without_prefix != old and old_without_prefix == extracted:
        return True
    return False


def update_section(text: str, heading: str, content: str, overwrite: bool) -> str:
    if not content:
        return text
    pattern = re.compile(rf"(?ms)^## {re.escape(heading)}\s*\n(.*?)(?=^## |\Z)")
    match = pattern.search(text)
    if not match:
        insert_at = text.find("\n## User Notes")
        block = f"\n## {heading}\n\n{content}\n"
        return text + block if insert_at == -1 else text[:insert_at] + block + text[insert_at:]
    existing = re.sub(r"<!--.*?-->", "", match.group(1), flags=re.S).strip()
    if existing and not overwrite:
        return text
    replacement = f"## {heading}\n\n{content}\n\n"
    return text[: match.start()] + replacement + text[match.end():]


def source_block(pdf_path: Path, extracted: ExtractedMetadata, existing: dict[str, Any] | None = None) -> str:
    existing = existing or {}
    journal = extracted.journal or str(existing.get("journal") or "")
    year = extracted.published_year or str(existing.get("published_year") or "")
    doi = extracted.doi or str(existing.get("doi") or "")
    lines = [
        f"- PDF: [{pdf_path.name}]({pdf_path.name})",
        f"- Journal: {journal}",
        f"- Year: {year}",
        f"- DOI: {doi}",
        f"- Metadata source: {extracted.source}",
    ]
    if extracted.warnings:
        lines.append(f"- Extraction warnings: {'; '.join(extracted.warnings)}")
    return "\n".join(lines)


def should_update_scalar_field(
    key: str,
    current: Any,
    value: str,
    extracted: ExtractedMetadata,
    overwrite_metadata: bool,
) -> bool:
    if not value:
        return False
    if overwrite_metadata or value_missing(current) or key in {"source_checksum", "source_path", "direction"}:
        return True
    if key in {"journal", "journal_abbr"} and extracted.doi:
        doi_journal = infer_journal_from_doi(extracted.doi)
        if not doi_journal:
            return False
        doi_abbr = journal_abbr_from_name(doi_journal)
        expected = doi_journal if key == "journal" else doi_abbr
        current_text = str(current or "").strip()
        return bool(expected and value == expected and current_text.casefold() != expected.casefold())
    return False


def paper_id(direction: str, title: str, year: int | None) -> str:
    parts = [direction, str(year) if year else "unknown", slugify(title)]
    return "-".join(part for part in parts if part)


def build_card(pdf_path: Path, direction: str, extracted: ExtractedMetadata) -> str:
    checksum = sha256_file(pdf_path)
    updated_at = datetime.now().astimezone().isoformat(timespec="seconds")
    title = extracted.title or clean_title_from_filename(pdf_path)
    lines = [
        "---",
        f"id: {yaml_string(paper_id(direction, title, extracted.published_year))}",
        f"title: {yaml_string(title)}",
        "authors: []",
        f"direction: {yaml_string(direction)}",
        f"source_path: {yaml_string(rel(pdf_path))}",
        f"source_checksum: {yaml_string(checksum)}",
        f"journal: {yaml_string(extracted.journal)}",
        f"journal_abbr: {yaml_string(extracted.journal_abbr)}",
        f"published_date: {yaml_string(str(extracted.published_year)) if extracted.published_year else 'null'}",
        f"published_year: {yaml_int_or_null(extracted.published_year)}",
        f"doi: {yaml_string(extracted.doi)}",
        'url: ""',
    ]
    for dimension in TAG_DIMENSIONS:
        lines.append(format_yaml_list_field(f"tags_{dimension}", extracted.tags.get(dimension, [])))
    lines.extend([
        format_yaml_list_field("analysis_types", extracted.analysis_types),
        format_yaml_list_field("method_tags", extracted.method_tags),
        format_yaml_list_field("highlight_tags", extracted.highlight_tags),
    ])
    lines.extend([
        'status: "unread"',
        'reading_priority: "medium"',
        f"updated_at: {yaml_string(updated_at)}",
        "---",
        "",
        f"# {title}",
        "",
        "## Source",
        "",
        source_block(pdf_path, extracted),
        "",
        "## Abstract",
        "",
        extracted.abstract,
        "",
        "## Keywords",
        "",
        "\n".join(f"- {keyword}" for keyword in extracted.keywords),
        "",
        "## Use Type Analysis",
        "",
        bullet_block(extracted.analysis_types),
        "",
        "## Method Analysis",
        "",
        bullet_block(extracted.method_tags),
        "",
        "## Acceptance Highlights",
        "",
        bullet_block(extracted.highlight_tags),
        "",
        "## Core Question",
        "",
        "",
        "## Method",
        "",
        "",
        "## Main Results",
        "",
        "",
        "## Relevance To My Thesis",
        "",
        "",
        "## User Notes",
        "",
        "<!-- User-maintained section. Scripts and workflows must NEVER overwrite this section. -->",
        "",
    ])
    return "\n".join(lines)


def update_existing_card(
    md_path: Path,
    pdf_path: Path,
    direction: str,
    extracted: ExtractedMetadata,
    overwrite_metadata: bool,
) -> str:
    text = md_path.read_text(encoding="utf-8", errors="replace")
    fm = parse_frontmatter(text)
    title = extracted.title or clean_title_from_filename(pdf_path)
    updated_at = datetime.now().astimezone().isoformat(timespec="seconds")
    if needs_ocr_warning(extracted.warnings) and not extracted.abstract and not extracted.journal and not extracted.doi:
        overwrite_metadata = False
    if not extracted.doi and not value_missing(fm.get("doi")):
        extracted.doi = str(fm.get("doi") or "").strip()
    doi_journal = infer_journal_from_doi(extracted.doi)
    if doi_journal:
        doi_abbr = journal_abbr_from_name(doi_journal)
        if not extracted.journal or extracted.journal_abbr != doi_abbr:
            extracted.journal = doi_journal
            extracted.journal_abbr = doi_abbr
        title = strip_journal_prefix(title, doi_journal)
    existing_title = str(fm.get("title") or "").strip()
    stripped_existing_title = strip_journal_prefix(existing_title, extracted.journal)
    if stripped_existing_title != existing_title and plausible_title(stripped_existing_title, pdf_path):
        title = stripped_existing_title

    fallback_analysis = infer_acceptance_analysis(text)
    analysis_types = merge_lists(extracted.analysis_types, fallback_analysis[0])
    method_tags = merge_lists(extracted.method_tags, fallback_analysis[1])
    highlight_tags = merge_lists(extracted.highlight_tags, fallback_analysis[2])

    if overwrite_metadata or should_replace_title(fm.get("title"), title, pdf_path, extracted.journal):
        text = replace_frontmatter_field(text, "title", f"title: {yaml_string(title)}")
        text = replace_frontmatter_field(text, "id", f"id: {yaml_string(paper_id(direction, title, extracted.published_year))}")
        text = re.sub(r"(?m)^# .*$", f"# {title}", text, count=1)

    scalar_fields = {
        "direction": direction,
        "source_path": rel(pdf_path),
        "source_checksum": sha256_file(pdf_path),
        "journal": extracted.journal,
        "journal_abbr": extracted.journal_abbr,
        "doi": extracted.doi,
    }
    for key, value in scalar_fields.items():
        if should_update_scalar_field(key, fm.get(key), value, extracted, overwrite_metadata):
            text = replace_frontmatter_field(text, key, f"{key}: {yaml_string(value)}")

    if extracted.published_year and (overwrite_metadata or value_missing(fm.get("published_year"))):
        text = replace_frontmatter_field(text, "published_year", f"published_year: {yaml_int_or_null(extracted.published_year)}")
        text = replace_frontmatter_field(text, "published_date", f"published_date: {yaml_string(str(extracted.published_year))}")

    for dimension in TAG_DIMENSIONS:
        key = f"tags_{dimension}"
        existing_tags = parse_list_value(fm.get(key))
        merged = merge_lists(existing_tags, extracted.tags.get(dimension, []))
        if overwrite_metadata or merged != existing_tags or key in fm:
            text = replace_frontmatter_field(text, key, format_yaml_list_field(key, merged))

    analysis_fields = {
        "analysis_types": analysis_types,
        "method_tags": method_tags,
        "highlight_tags": highlight_tags,
    }
    for key, values in analysis_fields.items():
        existing_values = parse_list_value(fm.get(key))
        merged = merge_lists(existing_values, values)
        if overwrite_metadata or merged != existing_values or key in fm:
            text = replace_frontmatter_field(text, key, format_yaml_list_field(key, merged))

    text = replace_frontmatter_field(text, "updated_at", f"updated_at: {yaml_string(updated_at)}")
    text = update_section(text, "Source", source_block(pdf_path, extracted, fm), overwrite=True)
    text = update_section(text, "Abstract", extracted.abstract, overwrite=overwrite_metadata)
    if extracted.keywords:
        keyword_block = "\n".join(f"- {keyword}" for keyword in extracted.keywords)
        text = update_section(text, "Keywords", keyword_block, overwrite=overwrite_metadata)
    text = update_section(text, "Use Type Analysis", bullet_block(analysis_types), overwrite=True)
    text = update_section(text, "Method Analysis", bullet_block(method_tags), overwrite=True)
    text = update_section(text, "Acceptance Highlights", bullet_block(highlight_tags), overwrite=True)
    return text


def configured_directions() -> list[str]:
    config = load_config()
    configured = [str(item) for item in config.get("directions", []) if str(item).strip()]
    paper_root = ROOT / "paper"
    existing = [
        path.name
        for path in sorted(paper_root.iterdir())
        if path.is_dir() and path.name != "web_search"
    ] if paper_root.exists() else []
    directions: list[str] = []
    for direction in [*configured, *existing]:
        if direction not in directions:
            directions.append(direction)
    return directions


def find_pdfs(direction: str, recursive: bool) -> list[Path]:
    base = ROOT / "paper" / direction
    if not base.exists():
        return []
    iterator = base.rglob("*.pdf") if recursive else base.glob("*.pdf")
    return sorted(path for path in iterator if path.is_file())


def make_cards(
    direction: str,
    recursive: bool,
    apply: bool,
    overwrite: bool,
    enrich_existing: bool,
    overwrite_metadata: bool,
    online_metadata: bool,
) -> int:
    pdfs = find_pdfs(direction, recursive)
    print(f"== {direction} ==")
    written = 0
    skipped = 0
    planned = 0
    enriched = 0
    for pdf_path in pdfs:
        md_path = pdf_path.with_suffix(".md")
        exists = md_path.exists()
        if exists and not overwrite and not enrich_existing:
            skipped += 1
            print(f"skip existing: {rel(md_path)}")
            continue

        extracted = extract_pdf_metadata(pdf_path, direction, online_metadata)
        if exists and overwrite:
            action = "overwrite"
            output = build_card(pdf_path, direction, extracted)
        elif exists and enrich_existing:
            action = "enrich"
            output = update_existing_card(md_path, pdf_path, direction, extracted, overwrite_metadata)
            enriched += 1
        else:
            action = "create"
            output = build_card(pdf_path, direction, extracted)

        planned += 1
        detail = []
        if extracted.journal:
            detail.append(extracted.journal_abbr or extracted.journal)
        if extracted.doi:
            detail.append("DOI")
        if extracted.abstract:
            detail.append("abstract")
        print(f"{action}: {rel(md_path)}" + (f" [{', '.join(detail)}]" if detail else ""))
        if apply:
            md_path.write_text(output, encoding="utf-8", newline="\n")
            written += 1

    print("")
    print(f"PDF files: {len(pdfs)}")
    print(f"Planned card operations: {planned}")
    print(f"Skipped existing cards: {skipped}")
    print(f"Existing cards enriched: {enriched}")
    if apply:
        print(f"Written cards: {written}")
    else:
        print("Dry run only. Add --apply to write cards.")
    return written


def main() -> None:
    parser = argparse.ArgumentParser(description="Create and enrich paper-wiki Markdown cards for PDF files.")
    parser.add_argument("--direction", action="append", help="Direction folder under paper/. Can be used more than once.")
    parser.add_argument("--all-directions", action="store_true", help="Scan every configured direction.")
    parser.add_argument("--recursive", action="store_true", help="Scan PDFs recursively.")
    parser.add_argument("--apply", action="store_true", help="Write Markdown cards.")
    parser.add_argument("--overwrite", action="store_true", help="Regenerate existing Markdown cards from scratch.")
    parser.add_argument("--enrich-existing", action="store_true", help="Update existing cards without touching User Notes.")
    parser.add_argument("--overwrite-metadata", action="store_true", help="Replace non-empty metadata fields and sections.")
    parser.add_argument("--online-metadata", action="store_true", help="Use Crossref/OpenAlex to fill journal, DOI, and year when local PDF text is incomplete.")
    args = parser.parse_args()

    if args.overwrite and args.enrich_existing:
        raise SystemExit("--overwrite and --enrich-existing are mutually exclusive.")

    directions = configured_directions() if args.all_directions or not args.direction else args.direction
    if not directions:
        raise SystemExit("No directions found. Add folders under paper/ or set directions in config.json.")
    total = 0
    for direction in directions:
        total += make_cards(
            direction=direction,
            recursive=args.recursive,
            apply=args.apply,
            overwrite=args.overwrite,
            enrich_existing=args.enrich_existing,
            overwrite_metadata=args.overwrite_metadata,
            online_metadata=args.online_metadata,
        )
    if len(directions) > 1:
        print("")
        print(f"Directions processed: {len(directions)}")
        if args.apply:
            print(f"Total written cards: {total}")


if __name__ == "__main__":
    main()
