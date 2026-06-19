"""17_verify_references.py - 본문 인용 vs 참고문헌 cross-check."""
import re
import json
import sys
from pathlib import Path
from collections import defaultdict

try:
    sys.stdout.reconfigure(encoding="utf-8")
except Exception:
    pass

M2 = Path(r"D:/Research/TSF/manuscript_v2")
RES = Path(r"D:/Research/TSF/results")

ch_files = sorted([p for p in M2.glob("*.md")
                    if p.name not in ("bibliography.md", "references_famous_cases.md",
                                      "00_toc.md", "README.md")])

print(f"Found {len(ch_files)} chapter files")

# Patterns
simple_cite = re.compile(
    r"\b([A-Z][a-zA-Z\-\.]+(?:\s+(?:et\s*al\.|&\s*[A-Z][a-zA-Z\-\.]+"
    r"|,\s*&?\s*[A-Z][a-zA-Z\-\.]+|\s*,\s*[A-Z][a-zA-Z\-\.]+))*)\s*\((\d{4}[a-z]?)\)"
)
korean_cite = re.compile(r"([가-힯]+(?:[ 랸&]\s*[가-힯]+)*)\s*\((\d{4}[a-z]?)\)")
ref_line = re.compile(r"^-\s+(.+?)\s*\((\d{4}[a-z]?)\)", re.MULTILINE)

def first_lastname(s):
    s = s.strip()
    first = re.split(r"[,\s&]", s)[0].strip()
    return first

def ref_first(s):
    s = s.strip()
    m = re.match(r"([A-Za-z\-가-힯]+)", s)
    return m.group(1) if m else s.split(",")[0].strip()

all_citations = defaultdict(set)
all_references = defaultdict(set)

for fp in ch_files:
    text = fp.read_text(encoding="utf-8")
    ref_match = re.search(r"##\s+[^#\n]_AAB_AAB?\xCC\x83?♍?\xC0\xFCぐAAB_\n(.+?)(?=\n##\s|\Z)", text, re.DOTALL)
    # Use simpler pattern for 참고문헌
    ref_match = re.search(r"##\s+[^#\n]*참고문헌[^#\n]*\n(.+?)(?=\n##\s|\Z)",
                          text, re.DOTALL)
    if ref_match:
        ref_section = ref_match.group(1)
        body = text[:ref_match.start()]
    else:
        ref_section = ""
        body = text

    for m in simple_cite.finditer(body):
        author_str, year = m.group(1), m.group(2)
        first = first_lastname(author_str)
        all_citations[fp.name].add((first, year))

    for m in korean_cite.finditer(body):
        author_str, year = m.group(1), m.group(2)
        first = re.split(r"[ &,]", author_str)[0].strip()
        if first:
            all_citations[fp.name].add((first, year))

    for m in ref_line.finditer(ref_section):
        ref_text, year = m.group(1).strip(), m.group(2)
        first = ref_first(ref_text)
        all_references[fp.name].add((first, year, ref_text[:120]))

# 통합 bibliography
biblio = M2 / "bibliography.md"
biblio_refs = set()
btext = biblio.read_text(encoding="utf-8")
for m in ref_line.finditer(btext):
    rt, yr = m.group(1).strip(), m.group(2)
    biblio_refs.add((ref_first(rt), yr, rt[:120]))

print()
print("=" * 78)
print("REFERENCE AUDIT - Chapter by Chapter")
print("=" * 78)

results = {
    "orphan_citations_per_chapter": defaultdict(list),
    "orphan_references_per_chapter": defaultdict(list),
    "biblio_orphans": [],
    "missing_in_biblio": set(),
}

all_used = set()
for ch, cits in all_citations.items():
    for au, yr in cits:
        all_used.add((au.lower(), yr))

print()
print("[Check 1] bibliography.md refs unused in any chapter body")
biblio_unused = []
for first, yr, snippet in biblio_refs:
    if (first.lower(), yr) not in all_used:
        biblio_unused.append((first, yr, snippet))

if biblio_unused:
    print(f"  {len(biblio_unused)} found:")
    for f, y, s in biblio_unused[:30]:
        print(f"  - {f} ({y}): {s[:80]}")
        results["biblio_orphans"].append({"author": f, "year": y, "snippet": s})
else:
    print("  OK (none)")

print()
print("[Check 2] Chapter-by-chapter: body cite vs chapter ref list")
for ch in sorted(all_citations.keys()):
    cits = all_citations[ch]
    refs = all_references[ch]
    if not cits and not refs:
        continue
    ref_keys = set((r[0].lower(), r[1]) for r in refs)
    cit_keys = set((c[0].lower(), c[1]) for c in cits)
    orphan_c = cit_keys - ref_keys
    orphan_r = ref_keys - cit_keys

    print(f"  {ch}")
    print(f"    body cites: {len(cits)}, chapter refs: {len(refs)}")
    if orphan_c:
        print(f"    [!] {len(orphan_c)} body citations missing from chapter ref list:")
        for au, yr in sorted(orphan_c):
            print(f"        - {au} ({yr})")
            results["orphan_citations_per_chapter"][ch].append({"author": au, "year": yr})

print()
print("[Check 3] body citations not in integrated bibliography.md")
biblio_keys = set((r[0].lower(), r[1]) for r in biblio_refs)
missing_list = set()
for ch, cits in all_citations.items():
    for au, yr in cits:
        if (au.lower(), yr) not in biblio_keys:
            missing_list.add((au, yr))

if missing_list:
    print(f"  {len(missing_list)} unique missing:")
    for au, yr in sorted(missing_list, key=lambda x: (x[0], x[1])):
        print(f"  - {au} ({yr})")
    results["missing_in_biblio"] = [{"author": a, "year": y} for a, y in missing_list]
else:
    print("  OK (none)")
    results["missing_in_biblio"] = []

# Convert defaultdicts to dicts for JSON
results["orphan_citations_per_chapter"] = {k: v for k, v in results["orphan_citations_per_chapter"].items()}
results["orphan_references_per_chapter"] = {k: v for k, v in results["orphan_references_per_chapter"].items()}

print()
print("=== SUMMARY ===")
print(f"Chapters checked:                  {len(ch_files)}")
print(f"Total in-body citations:           {sum(len(c) for c in all_citations.values())}")
print(f"Total chapter ref entries:         {sum(len(r) for r in all_references.values())}")
print(f"Total bibliography.md entries:     {len(biblio_refs)}")
print(f"Body cites missing from biblio:    {len(missing_list)}")
print(f"Biblio refs unused in body:        {len(biblio_unused)}")

RES.mkdir(exist_ok=True)
with open(RES/"reference_audit.json", "w", encoding="utf-8") as f:
    json.dump(results, f, indent=2, ensure_ascii=False)
print("Detail saved: results/reference_audit.json")
