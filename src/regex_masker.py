#!/usr/bin/env python3
"""Kural tabanli (regex) maskeleyici - iskelet surumu (hafta 8).

Su an yalnizca uc tur: PHONE, ID_NUMBER, DATE.

Kullanim:
    python src/regex_masker.py --text "Tel: 0532 123 45 67"
    python src/regex_masker.py --jsonl data/annotated/gold_first50.jsonl -o data/predictions/regex_v0.jsonl
"""
import argparse
import json
import re
from pathlib import Path

MONTHS = "Ocak|Şubat|Mart|Nisan|Mayıs|Haziran|Temmuz|Ağustos|Eylül|Ekim|Kasım|Aralık"
UP = "A-ZÇĞİÖŞÜ"

# (etiket, kalip, yakalama grubu). Grup 0 = kalibin tamami, 1 = parantez icindeki kisim.
# Liste sirasi = oncelik (ayni uzunlukta iki aday cakisirsa ustteki kazanir).
RULES = [
    # --- PHONE: +90 veya 0 ile baslar, alan kodu (parantezli olabilir), 3+2+2 hane, istege bagli dahili
    ("PHONE", re.compile(
        r"(?<!\d)(?:\+90|0)[\s.\-]?\(?\d{3}\)?[\s.\-]?\d{3}[\s.\-]?\d{2}[\s.\-]?\d{2}"
        r"(?:\s+dahili\s+\d{3,5})?(?!\d)"), 0),

    # --- DATE
    # 14.10.2026  14/10/26  1.11.26  14-10-2026
    ("DATE", re.compile(r"\b\d{1,2}[./\-]\d{1,2}[./\-](?:\d{4}|\d{2})\b"), 0),
    # 2026-11-12 (ISO)
    ("DATE", re.compile(r"\b\d{4}-\d{2}-\d{2}\b"), 0),
    # 14 Ekim 2026 / Ekim 2026
    ("DATE", re.compile(rf"\b(?:\d{{1,2}}\s+)?(?:{MONTHS})\s+\d{{4}}\b"), 0),

    # --- ID_NUMBER
    # 11 haneli T.C. kimlik no (ilk hane 0 olamaz, etrafinda baska rakam olamaz)
    ("ID_NUMBER", re.compile(r"(?<!\d)[1-9]\d{10}(?!\d)"), 0),
    # PRT-2026-004512  RAD-2026-118842  USG-884412
    ("ID_NUMBER", re.compile(rf"\b[{UP}]{{2,5}}-\d{{3,}}(?:-\d{{2,}})?\b"), 0),
    # 2026/45812  2026/10-7731  2026/G-30412  2026-U-3318  2026/ACİL-4471
    ("ID_NUMBER", re.compile(rf"\b20\d{{2}}[/\-](?:[{UP}]{{1,5}}-)?\d+(?:-\d+)?\b"), 0),
    # "dosya no 45817", "Prot: 4417209" : yalnizca sayi kismi
    ("ID_NUMBER", re.compile(r"(?i:\b(?:dosya|protokol|prot)\.?(?:\s*no)?\s*[:.]?\s*)(\d{4,8})(?!\d)"), 1),
]


def find_entities(text):
    """Metindeki varliklari [{start, end, label}] olarak dondurur."""
    cands = []
    for prio, (label, rx, grp) in enumerate(RULES):
        for m in rx.finditer(text):
            cands.append((m.start(grp), m.end(grp), label, prio))
    # uzun olan once, esitlikte oncelik sirasi; cakisanlari ele
    cands.sort(key=lambda c: (-(c[1] - c[0]), c[3]))
    kept = []
    for s, e, label, _ in cands:
        if all(e <= ks or s >= ke for ks, ke, _ in kept):
            kept.append((s, e, label))
    kept.sort()
    return [{"start": s, "end": e, "label": l} for s, e, l in kept]


def mask_text(text, entities):
    """Varliklari [ETIKET] ile degistirir (sagdan sola, ofsetler kaymasin diye)."""
    out = text
    for e in sorted(entities, key=lambda e: e["start"], reverse=True):
        out = out[:e["start"]] + f"[{e['label']}]" + out[e["end"]:]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--text")
    ap.add_argument("--jsonl")
    ap.add_argument("-o", "--output")
    args = ap.parse_args()

    if args.text:
        ents = find_entities(args.text)
        print(mask_text(args.text, ents))
        for e in ents:
            print(f"  {e['label']:<10} {args.text[e['start']:e['end']]!r}")
    elif args.jsonl:
        out_path = Path(args.output or "regex_pred.jsonl")
        out_path.parent.mkdir(parents=True, exist_ok=True)
        n = 0
        with open(args.jsonl, encoding="utf-8") as f, out_path.open("w", encoding="utf-8") as g:
            for line in f:
                if not line.strip():
                    continue
                r = json.loads(line)
                rec = {"id": r["id"], "family": r.get("family"), "text": r["text"],
                       "entities": find_entities(r["text"])}
                g.write(json.dumps(rec, ensure_ascii=False) + "\n")
                n += 1
        print(f"{n} not icin tahmin yazildi -> {out_path}")
    else:
        ap.error("--text veya --jsonl ver")


if __name__ == "__main__":
    main()
