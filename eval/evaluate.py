#!/usr/bin/env python3
"""Maskeleme sonuclarini degerlendirir (evaluation_definition.md v1).

Girdi: iki JSONL dosyasi. Her satir {id, text, entities[{start,end,label}]}.
  gold   : senin etiketledigin dogru cevaplar
  tahmin : sistemin buldugu varliklar (ayni id ve ayni text)

Kullanim:
    python eval/evaluate.py gold.jsonl tahmin.jsonl
    python eval/evaluate.py gold.jsonl tahmin.jsonl --show-errors
    python eval/evaluate.py gold.jsonl tahmin.jsonl --labels PHONE,ID_NUMBER,DATE
"""
import argparse
import json
import sys
from collections import Counter

LABELS = ["PATIENT_NAME", "PHYSICIAN_NAME", "DATE", "AGE",
          "ID_NUMBER", "PHONE", "INSTITUTION", "LOCATION"]
NAME_TYPES = ("PATIENT_NAME", "PHYSICIAN_NAME")
OUTCOMES = ("exact", "partial", "wrong_type", "miss")


def load(path):
    records = {}
    with open(path, encoding="utf-8") as f:
        for n, line in enumerate(f, 1):
            if not line.strip():
                continue
            r = json.loads(line)
            if r["id"] in records:
                sys.exit(f"{path}: satir {n}: tekrarlanan id {r['id']}")
            records[r["id"]] = r
    return records


def overlaps(a, b):
    return a["start"] < b["end"] and b["start"] < a["end"]


def classify(gold, preds):
    """Bir gold varlik icin exact / partial / wrong_type / miss dondurur."""
    for p in preds:
        if (p["start"], p["end"], p["label"]) == (gold["start"], gold["end"], gold["label"]):
            return "exact"
    for p in preds:  # ayni sinirlar, farkli tur
        if (p["start"], p["end"]) == (gold["start"], gold["end"]):
            return "wrong_type"
    over = [p for p in preds if overlaps(p, gold)]
    if not over:
        return "miss"
    if any(p["label"] == gold["label"] for p in over):
        return "partial"
    return "wrong_type"  # ortusuyor ama tur farkli (bkz. evaluation_definition.md, Netlestirmeler)


def is_leaked(gold, text, preds):
    """Gold varligin bosluk olmayan herhangi bir karakteri maskelenmediyse True."""
    covered = set()
    for p in preds:
        covered.update(range(p["start"], p["end"]))
    return any(not text[i].isspace() and i not in covered
               for i in range(gold["start"], gold["end"]))


def evaluate(gold_recs, pred_recs):
    """Sayilari dondurur: per[label] = Counter, details = hata listesi."""
    per = {l: Counter() for l in LABELS}
    details = []
    for nid, g in gold_recs.items():
        p = pred_recs.get(nid, {"text": g["text"], "entities": []})
        if p["text"] != g["text"]:
            sys.exit(f"{nid}: gold ve tahmin metni ayni degil")
        preds = p["entities"]
        gold_set = {(e["start"], e["end"], e["label"]) for e in g["entities"]}
        for e in g["entities"]:
            c = per[e["label"]]
            c["gold"] += 1
            out = classify(e, preds)
            c[out] += 1
            leak = is_leaked(e, g["text"], preds)
            if leak:
                c["leak"] += 1
            if out != "exact" or leak:
                details.append((nid, "gold", e["label"], out, leak, g["text"][e["start"]:e["end"]]))
        for e in preds:
            c = per[e["label"]]
            c["pred"] += 1
            if (e["start"], e["end"], e["label"]) in gold_set:
                c["pred_exact"] += 1
            if not any(overlaps(e, ge) for ge in g["entities"]):
                c["fp"] += 1
                details.append((nid, "pred", e["label"], "false_positive", False, g["text"][e["start"]:e["end"]]))
    return per, details


def prf(c):
    p = c["pred_exact"] / c["pred"] if c["pred"] else 0.0
    r = c["exact"] / c["gold"] if c["gold"] else 0.0
    f = 2 * p * r / (p + r) if p + r else 0.0
    return p, r, f


def total(per, labels):
    t = Counter()
    for l in labels:
        t.update(per[l])
    return t


def row(name, c):
    p, r, f = prf(c)
    leak = 100 * c["leak"] / c["gold"] if c["gold"] else 0.0
    return (f"{name:<22}{c['gold']:>5}{c['exact']:>7}{c['partial']:>8}{c['wrong_type']:>7}"
            f"{c['miss']:>6}{c['fp']:>5}{p:>8.3f}{r:>7.3f}{f:>7.3f}{leak:>9.1f}")


def print_report(per, n_notes, labels=None):
    labels = labels or LABELS
    head = (f"{'Tur':<22}{'Gold':>5}{'Exact':>7}{'Partial':>8}{'Wrong':>7}"
            f"{'Miss':>6}{'FP':>5}{'P':>8}{'R':>7}{'F1':>7}{'Leak%':>9}")
    print(f"{n_notes} not degerlendirildi\n")
    print(head)
    print("-" * len(head))
    for l in labels:
        print(row(l, per[l]))
    print("-" * len(head))
    print(row("GENEL", total(per, labels)))
    name_labels = [l for l in NAME_TYPES if l in labels]
    if name_labels:
        names = total(per, name_labels)
        miss = 100 * names["miss"] / names["gold"] if names["gold"] else 0.0
        leak = 100 * names["leak"] / names["gold"] if names["gold"] else 0.0
        print(f"\nIsim turleri (hasta + hekim): gold={names['gold']}  miss orani={miss:.1f}%  sizinti orani={leak:.1f}%")
    print("Not: birincil olcut Recall ve Leak%, F1 ikincildir (evaluation_definition.md Bolum 5).")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("gold")
    ap.add_argument("pred")
    ap.add_argument("--labels", help="virgulle ayrilmis turler; yalnizca bunlar olculur (ornek: PHONE,DATE)")
    ap.add_argument("--show-errors", action="store_true", help="kacirilan ve fazladan bulunan varliklari listele")
    ap.add_argument("--max-errors", type=int, default=60)
    args = ap.parse_args()

    gold, pred = load(args.gold), load(args.pred)
    labels = LABELS
    if args.labels:
        labels = [l.strip() for l in args.labels.split(",")]
        bad = [l for l in labels if l not in LABELS]
        if bad:
            sys.exit(f"bilinmeyen tur: {bad}")
        for recs in (gold, pred):
            for r in recs.values():
                r["entities"] = [e for e in r["entities"] if e["label"] in labels]
    extra = set(pred) - set(gold)
    if extra:
        print(f"UYARI: tahminde olup gold'da olmayan id'ler yok sayildi: {sorted(extra)[:5]}", file=sys.stderr)
    missing = set(gold) - set(pred)
    if missing:
        print(f"UYARI: {len(missing)} not icin tahmin yok, bos sayildi", file=sys.stderr)

    per, details = evaluate(gold, pred)
    print_report(per, len(gold), labels)

    if args.show_errors:
        print(f"\nHatalar (ilk {args.max_errors}):")
        for nid, side, label, outcome, leak, text in details[:args.max_errors]:
            tag = "  <-- SIZINTI" if leak else ""
            print(f"  {nid:<6} {side:<5} {label:<15} {outcome:<15} {text!r}{tag}")


if __name__ == "__main__":
    main()
