#!/usr/bin/env python3
"""Alt-kelime etiket hizalamasi gidis-donus testi (13. hafta iskeleti, adim 1).

Dogru (gold) etiketleri tokenizer ile BIO'ya cevirir, geri karakter araligina cevirir ve
ayni degerlendirme betigiyle puanlar. Model YOK: bu yalnizca hizalamanin bilgi kaybedip
kaybetmedigini olcer. Mukemmel hizalamada her sey 1.000 cikar; dusen yer, token sinirina
oturmayan varliklardir (ornek: ek ile kaynasmis kelime).

Kullanim:
    python model/check_alignment.py --tokenizer dbmdz/bert-base-turkish-cased
    python model/check_alignment.py --tokenizer dbmdz/bert-base-turkish-128k-cased
    python model/check_alignment.py --tokenizer /yerel/klasor --data data/annotated/gold_dev.jsonl
"""
import argparse
import json
import os
import subprocess
import sys
from collections import Counter

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from bio import TAGS, IGNORE, align_labels, decode_spans  # noqa: E402

EVAL = os.path.join(HERE, "..", "eval", "evaluate.py")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--tokenizer", required=True, help="Hugging Face adi veya yerel klasor")
    ap.add_argument("--data", default=os.path.join(HERE, "..", "data", "annotated", "gold_dev.jsonl"))
    ap.add_argument("--max-len", type=int, default=512)
    ap.add_argument("--out", default=os.path.join(HERE, "runs", "alignment_roundtrip.jsonl"))
    args = ap.parse_args()

    from transformers import AutoTokenizer
    tok = AutoTokenizer.from_pretrained(args.tokenizer)
    if not tok.is_fast:
        sys.exit("Hizalama icin 'fast' tokenizer gerekir (offset mapping).")

    records = [json.loads(l) for l in open(args.data, encoding="utf-8") if l.strip()]
    os.makedirs(os.path.dirname(args.out), exist_ok=True)
    n_tok, n_words, truncated, unk = 0, 0, [], 0
    with open(args.out, "w", encoding="utf-8") as f:
        for r in records:
            full = tok(r["text"], return_offsets_mapping=True, add_special_tokens=True)
            if len(full["input_ids"]) > args.max_len:
                truncated.append(r["id"])
            enc = tok(r["text"], return_offsets_mapping=True, truncation=True, max_length=args.max_len)
            offs = enc["offset_mapping"]
            ids = align_labels(r["entities"], offs)
            tags = [0 if i == IGNORE else i for i in ids]
            spans = decode_spans(tags, offs)
            n_tok += len(enc["input_ids"])
            n_words += len(r["text"].split())
            unk += sum(1 for i in enc["input_ids"] if i == tok.unk_token_id)
            f.write(json.dumps({"id": r["id"], "family": r.get("family"), "text": r["text"], "entities": spans},
                               ensure_ascii=False) + "\n")

    print(f"tokenizer: {args.tokenizer}   sozluk boyutu: {tok.vocab_size}")
    print(f"{len(records)} not, ortalama {n_tok / len(records):.1f} token/not, "
          f"{n_tok / max(n_words, 1):.2f} token/kelime, [UNK] tokeni: {unk}")
    print(f"{args.max_len} tokeni asan not: {len(truncated)} {truncated[:10]}")
    print(f"etiket sayisi: {len(TAGS)} (O + 8 tur x B/I)\n")
    sys.stdout.flush()
    subprocess.run([sys.executable, EVAL, args.data, args.out, "--show-errors", "--max-errors", "40"], check=False)


if __name__ == "__main__":
    main()
