#!/usr/bin/env python3
"""Satir ici etiketli notlari karakter ofsetli JSONL'ye cevirir.

Girdi bicimi (data/raw/*.txt):

    @@ n001 | outpatient
    Hasta {{PATIENT_NAME|Ahmet Yilmaz}}'in {{AGE|54 yasinda}} basvurdu.
    ikinci satir...
    @@ n002 | discharge
    ...

Cikti: her satir bir JSON nesnesi {id, family, text, entities[{start,end,label}]}
Ofsetler Unicode karakter (code point) bazinda, 0'dan baslar, [start, end).

Kullanim:
    python src/convert.py data/raw/notes_batch01.txt -o data/annotated/notes_batch01.jsonl
"""
import argparse
import json
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

LABELS = {
    "PATIENT_NAME", "PHYSICIAN_NAME", "DATE", "AGE",
    "ID_NUMBER", "PHONE", "INSTITUTION", "LOCATION",
}
FAMILIES = {"outpatient", "discharge", "radiology"}
MARK = re.compile(r"\{\{([A-Z_]+)\|(.*?)\}\}", re.DOTALL)
HEADER = re.compile(r"^@@\s*(\S+)\s*\|\s*(\S+)\s*$")


def parse_notes(path):
    """Dosyayi (id, family, ham_metin) uclulerine ayirir."""
    notes, cur = [], None
    for lineno, line in enumerate(Path(path).read_text(encoding="utf-8").splitlines(), 1):
        m = HEADER.match(line)
        if m:
            if cur:
                notes.append(cur)
            cur = {"id": m.group(1), "family": m.group(2), "lines": [], "lineno": lineno}
        elif cur is not None:
            cur["lines"].append(line)
        elif line.strip():
            raise ValueError(f"satir {lineno}: ilk '@@ id | family' basligindan once metin var")
    if cur:
        notes.append(cur)
    return [(n["id"], n["family"], "\n".join(n["lines"]).strip("\n"), n["lineno"]) for n in notes]


def convert(raw):
    """Ham isaretli metni (temiz_metin, varliklar) olarak dondurur."""
    raw = unicodedata.normalize("NFC", raw)
    parts, ents, pos, out_len = [], [], 0, 0
    for m in MARK.finditer(raw):
        label, span = m.group(1), m.group(2)
        if label not in LABELS:
            raise ValueError(f"bilinmeyen etiket: {label}")
        if not span:
            raise ValueError(f"bos span: {m.group(0)!r}")
        if "{{" in span or "}}" in span:
            raise ValueError(f"ic ice etiket yasak: {m.group(0)!r}")
        if span != span.strip():
            raise ValueError(f"span basinda/sonunda bosluk var: {m.group(0)!r}")
        before = raw[pos:m.start()]
        parts.append(before)
        out_len += len(before)
        start = out_len
        parts.append(span)
        out_len += len(span)
        ents.append({"start": start, "end": out_len, "label": label})
        pos = m.end()
    parts.append(raw[pos:])
    text = "".join(parts)
    if "{{" in text or "}}" in text:
        raise ValueError("kapanmamis veya hatali {{ }} isareti kaldi")
    for e in ents:  # son dogrulama
        assert text[e["start"]:e["end"]]
    return text, ents


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("input")
    ap.add_argument("-o", "--output")
    args = ap.parse_args()

    out_path = Path(args.output) if args.output else Path(args.input).with_suffix(".jsonl")
    out_path.parent.mkdir(parents=True, exist_ok=True)

    seen, errors, records = set(), [], []
    for nid, family, raw, lineno in parse_notes(args.input):
        if nid in seen:
            errors.append(f"{nid}: tekrarlanan id")
            continue
        seen.add(nid)
        if family not in FAMILIES:
            errors.append(f"{nid}: bilinmeyen aile '{family}'")
            continue
        try:
            text, ents = convert(raw)
        except ValueError as exc:
            errors.append(f"{nid} (satir {lineno}): {exc}")
            continue
        records.append({"id": nid, "family": family, "text": text, "entities": ents})

    if errors:
        print("HATALAR:", file=sys.stderr)
        for e in errors:
            print("  -", e, file=sys.stderr)
        sys.exit(1)

    with out_path.open("w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")

    labels = Counter(e["label"] for r in records for e in r["entities"])
    fams = Counter(r["family"] for r in records)
    empty = [r["id"] for r in records if not r["entities"]]
    print(f"{len(records)} not -> {out_path}")
    print("aileler:", dict(fams))
    print("varliklar:", dict(sorted(labels.items())))
    print("varliksiz notlar:", empty or "yok")


if __name__ == "__main__":
    main()
