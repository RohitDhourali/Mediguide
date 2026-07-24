"""
Parse the NNF 2018 formulary (extracted via pdftotext -layout) into
structured per-drug JSON records suitable for RAG indexing.

Strategy:
1. Split the raw text into pages (form-feed \f) and strip repeating
   headers/footers (page numbers, "NNF 2018", running chapter titles).
2. Split into chapters using the "Section II - Chapter N" markers, and
   capture the chapter title (the non-blank line(s) right after).
3. Within each chapter, find drug-entry boundaries: a standalone
   ALL-CAPS line (the drug name) that is immediately followed by a
   recognized field label (Dosage form, Indications, etc.) within a
   few lines. This avoids false positives from other incidental
   all-caps text.
4. For each entry, extract labeled fields using a normalization map
   that collapses the many spelling/punctuation variants seen in the
   source ("Contraindication/Precaution:", "Contraindications /
   Precautions:", etc.) into canonical keys.
5. Emit one JSON record per drug with both structured fields and a
   concatenated raw_text (used as the embedding text for RAG).
"""

import re
import json
from pathlib import Path

SRC = Path("output/extracted.txt")
OUT = Path("output/drug_records.json")

raw = SRC.read_text(encoding="utf-8", errors="ignore")
pages = raw.split("\f")

# ---------------------------------------------------------------------
# Step 1: strip page headers/footers
# Footers/headers are short lines that are just a page number, or
# "NNF 2018", or a running chapter title. We drop the first/last
# non-empty line of each page if it matches those patterns.
# ---------------------------------------------------------------------
HEADER_FOOTER_RE = re.compile(
    r"^\s*(\d{1,4}|NNF\s*2018|\d{1,4}\s{2,}NNF\s*2018|[A-Za-z][A-Za-z &,'’]*\s{3,}\d{1,4})\s*$"
)

cleaned_pages = []
for page in pages:
    lines = page.split("\n")
    # strip leading header/footer-like lines
    while lines and (HEADER_FOOTER_RE.match(lines[0]) or lines[0].strip() == ""):
        if lines[0].strip() == "":
            lines.pop(0)
            continue
        if HEADER_FOOTER_RE.match(lines[0]):
            lines.pop(0)
            continue
        break
    # strip trailing header/footer-like lines
    while lines and (HEADER_FOOTER_RE.match(lines[-1]) or lines[-1].strip() == ""):
        if lines[-1].strip() == "":
            lines.pop()
            continue
        if HEADER_FOOTER_RE.match(lines[-1]):
            lines.pop()
            continue
        break
    cleaned_pages.append("\n".join(lines))

text = "\n".join(cleaned_pages)

# ---------------------------------------------------------------------
# Step 2: split into chapters
# ---------------------------------------------------------------------
chapter_split_re = re.compile(r"Section\s+(I{1,3}V?|IV)\s*-\s*Chapter\s+(\d+)\s*\n+([^\n]+)\n([^\n]*)")

chapters = []
matches = list(chapter_split_re.finditer(text))
for i, m in enumerate(matches):
    section_roman, chapter_num, title_line1, title_line2 = (
        m.group(1), m.group(2), m.group(3), m.group(4)
    )
    # title only wraps onto a second line if the first line ends with '&'
    # (observed pattern e.g. "Drugs used in Neurological &" / "Psychiatric Disorders");
    # otherwise the following line is the first subsection heading, not part of the title.
    if title_line1.strip().endswith("&"):
        title = f"{title_line1.strip()} {title_line2.strip()}"
        start = m.end()
    else:
        title = title_line1.strip()
        # don't consume title_line2 (it's the first subsection heading / content)
        start = m.end() - len(title_line2) - 1  # -1 for the '\n' before title_line2
    start = m.end()
    end = matches[i + 1].start() if i + 1 < len(matches) else len(text)
    body = text[start:end]
    chapters.append({
        "section": f"Section {section_roman}",
        "chapter_num": int(chapter_num),
        "chapter_title": title,
        "body": body,
    })

print(f"Found {len(chapters)} chapters")

# ---------------------------------------------------------------------
# Step 3 + 4: within each chapter, find drug entries and fields
# ---------------------------------------------------------------------

# Canonical field keys and the regex (case-insensitive) that should map to them.
FIELD_PATTERNS = [
    ("generic_name", r"Generic\s*[Nn]ame"),
    ("dosage_form_and_strength", r"Dos(?:age|e)\s*form[s]?\s*(?:and|&)\s*strength[s]?|Dosage\s*from\s*and\s*strength|Dosage\s*Form\s*and\s*Schedule|Dosage\s*and\s*strength"),
    ("indications", r"Indications?"),
    ("contraindications_precautions", r"Contraindications?\s*/?\s*Precautions?|Contraindications?\s*and\s*Precautions?|Contraindications?"),
    ("precautions", r"^Precautions?"),
    ("dosage_schedule", r"Dosage\s*[Ss]chedule|Dosage\s*:"),
    ("adverse_effects", r"Adverse\s*[Ee]ffects?|Adverse\s*drug\s*reactions?"),
    ("drug_and_food_interactions", r"Drugs?\s*and\s*food\s*[Ii]nteractions?"),
    ("patient_information", r"Patient(?:'|’)?s?\s*information"),
    ("instructions_and_warnings", r"Instructions?\s*and\s*[Ww]arnings?"),
    ("mechanism_of_action", r"Mechanism\s*of\s*[Aa]ction"),
]

# Build one big alternation regex to find field-label lines, capturing which
# canonical key matched.
FIELD_LINE_RE = re.compile(
    r"^\s*(?P<label>" + "|".join(f"(?:{p})" for _, p in FIELD_PATTERNS) + r")\s*:\s*",
    re.MULTILINE,
)

def canonical_key(label_text):
    for key, pattern in FIELD_PATTERNS:
        if re.match(pattern, label_text.strip(), re.IGNORECASE):
            return key
    return "other"

# Drug name candidate: standalone all-caps line (allow spaces, digits, parens, commas, hyphens)
DRUG_NAME_RE = re.compile(r"^([A-Z][A-Z0-9 ,()\-/]{2,60})\s*$", re.MULTILINE)

records = []
rec_id = 0

for chap in chapters:
    body = chap["body"]
    # Find all candidate drug-name lines
    candidates = list(DRUG_NAME_RE.finditer(body))
    # Keep only those followed (within next 400 chars) by a recognized field label
    entry_starts = []
    for c in candidates:
        window = body[c.end(): c.end() + 400]
        if FIELD_LINE_RE.search(window):
            entry_starts.append(c)

    for i, c in enumerate(entry_starts):
        name = c.group(1).strip()
        start = c.start()
        end = entry_starts[i + 1].start() if i + 1 < len(entry_starts) else len(body)
        entry_text = body[start:end].strip()

        # Extract fields within this entry
        field_matches = list(FIELD_LINE_RE.finditer(entry_text))
        fields = {}
        for j, fm in enumerate(field_matches):
            key = canonical_key(fm.group("label"))
            f_start = fm.end()
            f_end = field_matches[j + 1].start() if j + 1 < len(field_matches) else len(entry_text)
            value = entry_text[f_start:f_end].strip()
            value = re.sub(r"\s*\n\s*", " ", value)  # de-wrap lines
            value = re.sub(r"\s{2,}", " ", value)
            if key in fields:
                fields[key] += " " + value
            else:
                fields[key] = value

        rec_id += 1
        records.append({
            "id": f"drug_{rec_id:04d}",
            "chapter_title": chap["chapter_title"],
            "drug_name": name,
            "section": chap["section"],
            "chapter_num": chap["chapter_num"],
            
            "fields": fields,
            "raw_text": re.sub(r"\s{2,}", " ", entry_text.replace("\n", " ")).strip(),
        })

print(f"Extracted {len(records)} drug records")
OUT.write_text(json.dumps(records, indent=2, ensure_ascii=False), encoding="utf-8")
print(f"Wrote {OUT}")
