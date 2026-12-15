#!/usr/bin/env python3
"""Regresyon testi: eval/probes.jsonl icindeki sinama dizeleri regex maskeleyiciyle kosulur.

Her satir: {id, marked, category, origin, known_miss}
  marked     : {{ETIKET|metin}} isaretli ornek (convert.py ile ayni bicim). Isaretsiz = hicbir sey maskelenmemeli.
  known_miss : true ise regex'in bu ornekte HATA yapmasi beklenir (bilinen eksik).

Bir ornek "gecer" = her gold varlik tam eslesir (exact), fazladan tahmin yok (false positive yok).
Test su durumlarda BASARISIZ olur:
  - known_miss=false olan bir ornek bozulursa  (REGRESYON)
  - known_miss=true olan bir ornek duzelirse   (IYILESME: dosyada known_miss'i false yap, durumu kayda gecir)

Kullanim:
    python eval/test_probes.py            # test (CI/commit oncesi)
    python eval/test_probes.py --report   # kategori bazli tablo
Kurallari her degistirdiginde calistir.
"""
import json
import os
import sys
from collections import defaultdict

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "src"))
from convert import convert  # noqa: E402
from regex_masker import find_entities  # noqa: E402

PROBES = os.path.join(HERE, "probes.jsonl")


def load():
    with open(PROBES, encoding="utf-8") as f:
        return [json.loads(l) for l in f if l.strip()]


def run_probe(p):
    text, gold = convert(p["marked"])
    pred = find_entities(text)
    g = {(e["start"], e["end"], e["label"]) for e in gold}
    q = {(e["start"], e["end"], e["label"]) for e in pred}
    return g == q, text, sorted(g - q), sorted(q - g)


def main():
    probes = load()
    ids = [p["id"] for p in probes]
    assert len(ids) == len(set(ids)), "tekrarlanan probe id"
    bad, by_cat = [], defaultdict(lambda: [0, 0])
    for p in probes:
        ok, text, missed, extra = run_probe(p)
        by_cat[p["category"]][1] += 1
        by_cat[p["category"]][0] += ok
        expected_ok = not p["known_miss"]
        if ok != expected_ok:
            kind = "REGRESYON" if expected_ok else "IYILESME (known_miss -> false yap)"
            bad.append(f"{kind}: {p['id']} {text!r} kacirilan={[text[s:e] for s, e, _ in missed]} fazla={[text[s:e] for s, e, _ in extra]}")
    n_ok = sum(v[0] for v in by_cat.values())
    n_known = sum(1 for p in probes if p["known_miss"])
    print(f"{len(probes)} sinama dizesi: {n_ok} gecer, {len(probes) - n_ok} hata ({n_known} tanesi bilinen eksik)")
    if "--report" in sys.argv:
        print(f"\n{'kategori':<20}{'gecer':>6}{'toplam':>8}")
        for c, (a, b) in sorted(by_cat.items()):
            print(f"{c:<20}{a:>6}{b:>8}")
        print("\nBilinen eksikler:")
        for p in probes:
            if p["known_miss"]:
                print(f"  {p['id']} [{p['category']}] {convert(p['marked'])[0]!r}")
    if bad:
        print()
        for b in bad:
            print("HATA ", b)
        sys.exit(1)
    print("OK    tum sinama dizeleri beklenen durumda")


if __name__ == "__main__":
    main()
