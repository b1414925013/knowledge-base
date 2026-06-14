#!/usr/bin/env python3
"""
lint.py - Knowledge Base Health Check

Performs 9 checks on the wiki/ directory and writes a report to
wiki/outputs/lint-YYYY-MM-DD.md
"""

import hashlib
import os
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

try:
    import yaml
except ImportError:
    print("ERROR: PyYAML is required. pip install pyyaml")
    sys.exit(1)

# === Configuration ===
BASE_DIR = Path(__file__).resolve().parent.parent
WIKI_DIR = BASE_DIR / "wiki"
RAW_DIR = BASE_DIR / "raw"
OUTPUTS_DIR = WIKI_DIR / "outputs"
INDEX_FILE = WIKI_DIR / "index.md"
LOG_FILE = WIKI_DIR / "log.md"
OVERVIEW_FILE = WIKI_DIR / "overview.md"
QUESTIONS_FILE = WIKI_DIR / "QUESTIONS.md"

SYSTEM_FILES = {"index.md", "log.md", "overview.md", "QUESTIONS.md"}
STALE_THRESHOLDS = {"high": 90, "medium": 180, "low": 365}

REPORT_DATE = datetime.now().strftime("%Y-%m-%d")
REPORT_FILE = OUTPUTS_DIR / f"lint-{REPORT_DATE}.md"


# === Helper Functions ===

def get_all_md_files(directory: Path):
    """Recursively collect all .md files in directory."""
    return sorted(directory.rglob("*.md"))


def parse_frontmatter(filepath: Path):
    """Parse YAML frontmatter from a markdown file. Returns (frontmatter_dict, body_text)."""
    content = filepath.read_text(encoding="utf-8")
    fm = {}
    body = content
    if content.startswith("---"):
        parts = content.split("---", 2)
        if len(parts) >= 3:
            try:
                fm = yaml.safe_load(parts[1]) or {}
            except yaml.YAMLError:
                fm = {"__invalid__": True}
            body = parts[2]
    return fm, body


def extract_wikilinks(body: str):
    """Extract all [[target]] from body text, returning target names."""
    return re.findall(r'\[\[([^\]]+?)\]\]', body)


def slugify(name: str):
    """Convert a page name to a filename slug (lowercase, hyphens)."""
    return name.lower().strip().replace(" ", "-")


def jaccard_similarity(s1: str, s2: str):
    """Compute Jaccard similarity between two strings (bigram-based)."""
    set1 = set(s1[i:i+2] for i in range(len(s1)-1))
    set2 = set(s2[i:i+2] for i in range(len(s2)-1))
    if not set1 and not set2:
        return 1.0
    intersection = set1 & set2
    union = set1 | set2
    return len(intersection) / len(union)


def compute_sha256(filepath: Path):
    """Compute SHA-256 hash of a file."""
    h = hashlib.sha256()
    with open(filepath, "rb") as f:
        for chunk in iter(lambda: f.read(4096), b""):
            h.update(chunk)
    return h.hexdigest()


def has_chinese(text: str):
    """Check if text contains Chinese characters."""
    return bool(re.search(r'[一-鿿㐀-䶿]', text))


def get_all_slugs(directory: Path):
    """Return dict of slug -> filepath for all md files in directory."""
    slugs = {}
    for f in get_all_md_files(directory):
        rel = f.relative_to(WIKI_DIR)
        slug = str(rel.with_suffix("")).replace("\\", "/")
        slugs[slug] = f
    return slugs


def is_system_file(filepath: Path):
    """Check if a file is a system file (should be graph-excluded)."""
    rel = filepath.relative_to(WIKI_DIR)
    return (rel.name in SYSTEM_FILES or
            str(rel).startswith("outputs") or
            str(rel).startswith("templates"))


# === Checks ===

def check_frontmatter(files, all_slugs):
    """Check 1: YAML frontmatter validity."""
    issues = []
    for fpath in files:
        if is_system_file(fpath) or str(fpath).startswith(str(WIKI_DIR / "templates")):
            continue
        fm, body = parse_frontmatter(fpath)
        if fm.get("__invalid__"):
            issues.append(f"- WARN **{fpath.relative_to(WIKI_DIR)}**: YAML frontmatter parse failed")
            continue
        if "type" not in fm:
            issues.append(f"- WARN **{fpath.relative_to(WIKI_DIR)}**: missing `type` field")
        if "date" not in fm and fm.get("type") not in ("system-index", "system-log", "system-overview", "system-questions"):
            issues.append(f"- WARN **{fpath.relative_to(WIKI_DIR)}**: missing `date` field")
    return issues


def check_broken_wikilinks(files, all_slugs):
    """Check 2: Broken wikilinks - [[xxx]] referencing non-existent pages."""
    issues = []
    for fpath in files:
        if is_system_file(fpath):
            continue
        if str(fpath).startswith(str(WIKI_DIR / "templates")):
            continue
        fm, body = parse_frontmatter(fpath)
        links = extract_wikilinks(body)
        for link in links:
            link_slug = link.strip()
            if "|" in link_slug:
                link_slug = link_slug.split("|")[0].strip()
            if "/" in link_slug:
                link_slug = link_slug.replace("wiki/", "", 1) if link_slug.startswith("wiki/") else link_slug

            link_key = link_slug.lower().replace(" ", "-")
            base_name = link_key.split("/")[-1] if "/" in link_key else link_key

            exists = False
            for slug, sfpath in all_slugs.items():
                if slug == link_key or slug == base_name or slug.endswith("/" + base_name):
                    exists = True
                    break

            if not exists and not has_chinese(link_slug) and not link_slug.startswith("http"):
                if link_key not in ("log", "index", "overview", "questions", "ingest", "query", "reflect", "merge", "lint"):
                    issues.append(f"- WARN **{fpath.relative_to(WIKI_DIR)}**: broken wikilink `[[{link_slug}]]` points to non-existent page")
    return issues


def check_index_consistency(all_slugs):
    """Check 3: Index consistency - files listed in index.md should exist."""
    issues = []
    if not INDEX_FILE.exists():
        return ["- ERROR wiki/index.md does not exist"]

    fm, body = parse_frontmatter(INDEX_FILE)
    links = extract_wikilinks(body)
    for link in links:
        link_slug = link.strip()
        if "|" in link_slug:
            link_slug = link_slug.split("|")[0].strip()

        exists = False
        for slug in all_slugs:
            if slug == link_slug or slug.endswith("/" + link_slug):
                exists = True
                break
        if not exists:
            issues.append(f"- WARN **index.md references**: `[[{link_slug}]]` points to non-existent file")

    return issues


def check_stub_pages(files):
    """Check 4: Stub pages - body text < 100 characters."""
    issues = []
    for fpath in files:
        if is_system_file(fpath) or str(fpath).startswith(str(WIKI_DIR / "templates")):
            continue
        fm, body = parse_frontmatter(fpath)
        body_stripped = body.strip()
        # Remove html comments
        body_stripped = re.sub(r'<!--.*?-->', '', body_stripped, flags=re.DOTALL)
        if len(body_stripped) < 100:
            issues.append(f"- WARN **{fpath.relative_to(WIKI_DIR)}**: stub page (<100 chars, currently {len(body_stripped)})")
    return issues


def check_duplicate_concepts(all_slugs):
    """Check 5: Near-duplicate concept names (Jaccard similarity > 0.7)."""
    issues = []
    concept_files = []
    for slug, fpath in all_slugs.items():
        if slug.startswith("concepts/") and fpath.suffix == ".md":
            concept_name = slug.replace("concepts/", "", 1)
            concept_files.append((concept_name, fpath))

    for i in range(len(concept_files)):
        for j in range(i+1, len(concept_files)):
            name1, _ = concept_files[i]
            name2, _ = concept_files[j]
            sim = jaccard_similarity(name1, name2)
            if sim > 0.7:
                issues.append(f"- WARN **near-duplicate concept**: `{name1}` <-> `{name2}` (Jaccard: {sim:.2f})")
    return issues


def check_sha256_integrity(files):
    """Check 6: SHA-256 integrity - compare raw file hashes with stored values."""
    issues = []
    for fpath in files:
        if not str(fpath.relative_to(WIKI_DIR)).startswith("sources/"):
            continue
        fm, body = parse_frontmatter(fpath)
        raw_file = fm.get("raw_file", "")
        stored_hash = fm.get("raw_sha256", "")
        if not raw_file or not stored_hash:
            continue
        raw_path = BASE_DIR / raw_file
        if not raw_path.exists():
            issues.append(f"- WARN **{fpath.relative_to(WIKI_DIR)}**: raw_file `{raw_file}` does not exist")
            continue
        current_hash = compute_sha256(raw_path)
        if current_hash != stored_hash:
            issues.append(f"- ERROR **{fpath.relative_to(WIKI_DIR)}**: SOURCE MODIFIED - raw_sha256 mismatch (stored: {stored_hash[:16]}..., current: {current_hash[:16]}...)")
    return issues


def check_stale_pages(files):
    """Check 7: Stale pages exceeding domain_volatility threshold."""
    issues = []
    now = datetime.now()
    for fpath in files:
        if is_system_file(fpath) or str(fpath).startswith(str(WIKI_DIR / "templates")):
            continue
        fm, body = parse_frontmatter(fpath)
        if not fm or not isinstance(fm, dict):
            continue

        last_reviewed_str = fm.get("last_reviewed", "")
        if not last_reviewed_str:
            continue

        volatility = fm.get("domain_volatility", "medium")
        threshold_days = STALE_THRESHOLDS.get(volatility, 180)

        try:
            last_reviewed = datetime.strptime(str(last_reviewed_str), "%Y-%m-%d")
            days_since = (now - last_reviewed).days
            if days_since > threshold_days:
                issues.append(
                    f"- WARN **{fpath.relative_to(WIKI_DIR)}**: page stale (volatility={volatility}, "
                    f"threshold={threshold_days}d, days_since_review={days_since}d)"
                )
        except ValueError:
            issues.append(f"- WARN **{fpath.relative_to(WIKI_DIR)}**: `last_reviewed` date format invalid ({last_reviewed_str})")
    return issues


def check_cross_language_duplicates(files, all_slugs):
    """Check 8: Cross-language duplication - aliases overlap between concept pages."""
    issues = []
    concept_pages = []
    for fpath in files:
        rel = fpath.relative_to(WIKI_DIR)
        if not str(rel).startswith("concepts/"):
            continue
        fm, body = parse_frontmatter(fpath)
        if not fm or not isinstance(fm, dict):
            continue
        aliases = fm.get("aliases") or []
        title = fm.get("title", "")
        concept_pages.append({
            "slug": str(rel),
            "title": title,
            "aliases": [a.lower().strip() for a in aliases],
            "path": fpath,
        })

    # Check aliases overlap between concept pages
    for i in range(len(concept_pages)):
        for j in range(i+1, len(concept_pages)):
            p1 = concept_pages[i]
            p2 = concept_pages[j]
            overlap = set(p1["aliases"]) & set(p2["aliases"])
            if overlap:
                issues.append(
                    f"- WARN **alias overlap**: `{p1['slug']}` and `{p2['slug']}` share aliases: {overlap}"
                )
    return issues


def check_wikilink_format(files, all_slugs):
    """Check 9: Wikilink format - detect non-English-slug wikilinks."""
    issues = []
    for fpath in files:
        if is_system_file(fpath) or str(fpath).startswith(str(WIKI_DIR / "templates")):
            continue
        fm, body = parse_frontmatter(fpath)
        links = extract_wikilinks(body)
        for link in links:
            link_clean = link.strip()
            if "|" in link_clean:
                link_target = link_clean.split("|")[0].strip()
                link_display = link_clean.split("|")[1].strip()
            else:
                link_target = link_clean
                link_display = ""

            # Check for Chinese characters in wikilink target
            if has_chinese(link_target):
                issues.append(
                    f"- WARN **{fpath.relative_to(WIKI_DIR)}**: non-standard wikilink `[[{link_target}]]` - "
                    f"target contains Chinese, should use English lowercase-hyphen slug"
                )
            # Check for underscore format
            elif "_" in link_target:
                issues.append(
                    f"- WARN **{fpath.relative_to(WIKI_DIR)}**: non-standard wikilink `[[{link_target}]]` - "
                    f"target contains underscores, should use hyphens"
                )
            # Check for CamelCase
            elif re.match(r'^[A-Z][a-z]+[A-Z]', link_target):
                issues.append(
                    f"- WARN **{fpath.relative_to(WIKI_DIR)}**: non-standard wikilink `[[{link_target}]]` - "
                    f"target uses CamelCase, should use lowercase-hyphen"
                )

            # Check for alias broken links
            if link_display and link_display != link_target:
                display_slug = link_display.lower().strip().replace(" ", "-")
                target_exists = False
                for slug in all_slugs:
                    if slug == link_target or slug.endswith("/" + link_target):
                        target_exists = True
                        break
                if not target_exists:
                    issues.append(
                        f"- WARN **{fpath.relative_to(WIKI_DIR)}**: alias target `[[{link_target}|{link_display}]]` - "
                        f"target page does not exist"
                    )
    return issues


def main():
    print("[*] Running Knowledge Base Lint...\n")

    OUTPUTS_DIR.mkdir(parents=True, exist_ok=True)

    # Get all wiki .md files
    all_files = get_all_md_files(WIKI_DIR)
    all_slugs = get_all_slugs(WIKI_DIR)

    print(f"[*] Found {len(all_files)} .md files in wiki/")
    print(f"[*] Found {len(all_slugs)} unique slugs\n")

    # Run all checks
    print("  [1/9] YAML frontmatter validity...")
    issues_fm = check_frontmatter(all_files, all_slugs)

    print("  [2/9] Broken Wikilinks...")
    issues_links = check_broken_wikilinks(all_files, all_slugs)

    print("  [3/9] Index consistency...")
    issues_index = check_index_consistency(all_slugs)

    print("  [4/9] Stub pages...")
    issues_stub = check_stub_pages(all_files)

    print("  [5/9] Duplicate concept names...")
    issues_dup = check_duplicate_concepts(all_slugs)

    print("  [6/9] SHA-256 integrity...")
    issues_sha = check_sha256_integrity(all_files)

    print("  [7/9] Stale pages...")
    issues_stale = check_stale_pages(all_files)

    print("  [8/9] Cross-language duplicates...")
    issues_xling = check_cross_language_duplicates(all_files, all_slugs)

    print("  [9/9] Wikilink format...")
    issues_wl = check_wikilink_format(all_files, all_slugs)

    # Compile report
    all_issues = {
        "1. YAML frontmatter validity": issues_fm,
        "2. Broken Wikilinks": issues_links,
        "3. Index consistency": issues_index,
        "4. Stub pages": issues_stub,
        "5. Duplicate concept names": issues_dup,
        "6. SHA-256 integrity (SOURCE MODIFIED)": issues_sha,
        "7. Stale pages": issues_stale,
        "8. Cross-language duplicates": issues_xling,
        "9. Wikilink format": issues_wl,
    }

    total_issues = sum(len(v) for v in all_issues.values())

    report_lines = []
    report_lines.append("---")
    report_lines.append("type: lint-report")
    report_lines.append("graph-excluded: true")
    report_lines.append("---")
    report_lines.append("")
    report_lines.append(f"# Lint Report -- {REPORT_DATE}")
    report_lines.append("")
    report_lines.append(f"**Total**: {total_issues} issues")
    report_lines.append("")

    for check_name, issues in all_issues.items():
        report_lines.append(f"## {check_name}")
        report_lines.append("")
        if not issues:
            report_lines.append("- PASS")
        else:
            for issue in issues:
                report_lines.append(issue)
        report_lines.append("")

    report = "\n".join(report_lines)

    REPORT_FILE.write_text(report, encoding="utf-8")

    print(f"\n{'='*60}")
    print("Lint Report Summary")
    print(f"{'='*60}")
    for check_name, issues in all_issues.items():
        status = f"FAIL ({len(issues)} issues)" if issues else "PASS"
        print(f"  {check_name}: {status}")
    print(f"\nReport written to: outputs/lint-{REPORT_DATE}.md")
    print(f"Total issues: {total_issues}")

    return 0 if total_issues == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
