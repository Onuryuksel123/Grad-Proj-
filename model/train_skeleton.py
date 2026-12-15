#!/usr/bin/env python3
"""13. hafta model-yolu iskeleti, adim 2: kisa ince ayar + tahmin + puanlama.

AMAC: yolun var oldugunu gostermek (yukle -> hizala -> ince ayar -> tahmin -> ayni betikle puanla).
DOGRULUK IDDIASI YOKTUR: kucuk alt kume, birkac epok, hepsi gelistirme (dev) notu.

Kullanim (Codespaces):
    pip install -r requirements-model.txt
    python model/train_skeleton.py --model dbmdz/bert-base-turkish-cased
    python model/train_skeleton.py --model dbmdz/bert-base-turkish-128k-cased --out model/runs/128k

Cikti (--out klasoru): run_info.json (cihaz, epok suresi, surumler), eval_gold.jsonl,
predictions.jsonl, results.txt (evaluate.py ciktisi).
"""
import argparse
import json
import os
import platform
import random
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from bio import ID2TAG, IGNORE, TAGS, align_labels, decode_spans  # noqa: E402

EVAL = os.path.join(HERE, "..", "eval", "evaluate.py")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--model", required=True, help="Hugging Face adi veya yerel klasor")
    ap.add_argument("--data", default=os.path.join(HERE, "..", "data", "annotated", "gold_dev.jsonl"))
    ap.add_argument("--n-train", type=int, default=60)
    ap.add_argument("--n-eval", type=int, default=40)
    ap.add_argument("--epochs", type=int, default=3)
    ap.add_argument("--batch-size", type=int, default=8)
    ap.add_argument("--lr", type=float, default=5e-5)
    ap.add_argument("--max-len", type=int, default=256)
    ap.add_argument("--seed", type=int, default=13)
    ap.add_argument("--out", default=os.path.join(HERE, "runs", "skeleton"))
    args = ap.parse_args()

    import torch
    import transformers
    from transformers import AutoModelForTokenClassification, AutoTokenizer, get_linear_schedule_with_warmup

    random.seed(args.seed)
    torch.manual_seed(args.seed)
    os.makedirs(args.out, exist_ok=True)
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    dev_name = torch.cuda.get_device_name(0) if device.type == "cuda" else f"CPU ({platform.processor() or platform.machine()}, {torch.get_num_threads()} thread)"
    print(f"cihaz: {dev_name}")

    records = [json.loads(l) for l in open(args.data, encoding="utf-8") if l.strip()]
    random.shuffle(records)
    train = records[:args.n_train]
    held = records[args.n_train:args.n_train + args.n_eval]
    print(f"egitim {len(train)} not, puanlama {len(held)} not (ikisi de DEV; sonuc dogruluk iddiasi degildir)")

    tok = AutoTokenizer.from_pretrained(args.model)
    if not tok.is_fast:
        sys.exit("fast tokenizer gerekir")
    model = AutoModelForTokenClassification.from_pretrained(
        args.model, num_labels=len(TAGS), id2label=ID2TAG, label2id={v: k for k, v in ID2TAG.items()})
    model.to(device)
    n_params = sum(p.numel() for p in model.parameters())

    def encode(r):
        enc = tok(r["text"], return_offsets_mapping=True, truncation=True, max_length=args.max_len)
        return enc["input_ids"], enc["offset_mapping"], align_labels(r["entities"], enc["offset_mapping"])

    def batches(items, shuffle):
        order = list(range(len(items)))
        if shuffle:
            random.shuffle(order)
        for i in range(0, len(order), args.batch_size):
            chunk = [items[j] for j in order[i:i + args.batch_size]]
            width = max(len(c[0]) for c in chunk)
            ids = torch.full((len(chunk), width), tok.pad_token_id, dtype=torch.long)
            att = torch.zeros((len(chunk), width), dtype=torch.long)
            lab = torch.full((len(chunk), width), IGNORE, dtype=torch.long)
            for k, (i_, _, l_) in enumerate(chunk):
                ids[k, :len(i_)] = torch.tensor(i_)
                att[k, :len(i_)] = 1
                lab[k, :len(l_)] = torch.tensor(l_)
            yield ids.to(device), att.to(device), lab.to(device)

    enc_train = [encode(r) for r in train]
    n_trunc = sum(1 for r in train + held if len(tok(r["text"])["input_ids"]) > args.max_len)
    steps = args.epochs * ((len(enc_train) + args.batch_size - 1) // args.batch_size)
    opt = torch.optim.AdamW(model.parameters(), lr=args.lr, weight_decay=0.01)
    sched = get_linear_schedule_with_warmup(opt, int(0.1 * steps), steps)

    epoch_seconds, epoch_loss = [], []
    for ep in range(1, args.epochs + 1):
        model.train()
        if device.type == "cuda":
            torch.cuda.synchronize()
        t0 = time.perf_counter()
        total, nb = 0.0, 0
        for ids, att, lab in batches(enc_train, True):
            out = model(input_ids=ids, attention_mask=att, labels=lab)
            out.loss.backward()
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            opt.step()
            sched.step()
            opt.zero_grad()
            total += out.loss.item()
            nb += 1
        if device.type == "cuda":
            torch.cuda.synchronize()
        epoch_seconds.append(round(time.perf_counter() - t0, 2))
        epoch_loss.append(round(total / max(nb, 1), 4))
        print(f"epok {ep}/{args.epochs}: {epoch_seconds[-1]} sn, ortalama kayip {epoch_loss[-1]}")

    # tahmin
    model.eval()
    pred_path = os.path.join(args.out, "predictions.jsonl")
    gold_path = os.path.join(args.out, "eval_gold.jsonl")
    t0 = time.perf_counter()
    with open(pred_path, "w", encoding="utf-8") as fp, open(gold_path, "w", encoding="utf-8") as fg:
        for r in held:
            ids, offs, _ = encode(r)
            with torch.no_grad():
                logits = model(input_ids=torch.tensor([ids], device=device)).logits[0]
            tags = logits.argmax(-1).tolist()
            spans = decode_spans(tags, offs)
            fp.write(json.dumps({"id": r["id"], "family": r.get("family"), "text": r["text"], "entities": spans}, ensure_ascii=False) + "\n")
            fg.write(json.dumps(r, ensure_ascii=False) + "\n")
    predict_seconds = round(time.perf_counter() - t0, 2)

    info = {
        "model": args.model, "device": dev_name, "parameters": n_params,
        "n_train": len(train), "n_eval": len(held), "epochs": args.epochs, "batch_size": args.batch_size,
        "lr": args.lr, "max_len": args.max_len, "seed": args.seed,
        "notes_over_max_len": n_trunc,
        "epoch_seconds": epoch_seconds, "mean_epoch_seconds": round(sum(epoch_seconds) / len(epoch_seconds), 2),
        "epoch_mean_loss": epoch_loss, "predict_seconds": predict_seconds,
        "predict_ms_per_note": round(1000 * predict_seconds / max(len(held), 1), 1),
        "versions": {"python": platform.python_version(), "torch": torch.__version__, "transformers": transformers.__version__},
        "note": "Iskelet kosusu: dogruluk iddiasi yoktur.",
    }
    json.dump(info, open(os.path.join(args.out, "run_info.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print(f"\nepok basina ortalama {info['mean_epoch_seconds']} sn ({dev_name}), tahmin {info['predict_ms_per_note']} ms/not")

    res = subprocess.run([sys.executable, EVAL, gold_path, pred_path], capture_output=True, text=True)
    open(os.path.join(args.out, "results.txt"), "w", encoding="utf-8").write(res.stdout)
    print(res.stdout)
    print(f"cikti klasoru: {args.out}")


if __name__ == "__main__":
    main()
