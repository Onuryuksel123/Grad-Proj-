#!/usr/bin/env python3
"""Cevrimdisi test: gercek BERTurk indirmeden hizalama ve egitim yolunu dener.

1) bio.py birim testleri (sahte ofsetlerle)
2) Kucuk bir WordPiece tokenizer'i derlemden egitir, rastgele agirlikli minik bir BERT olusturur,
   check_alignment.py ve train_skeleton.py'yi 1 epok kosturur. Amac: kodun uctan uca calistigini dogrulamak.

Kosum: python model/test_pipeline.py   (torch ve transformers gerekir)
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from bio import IGNORE, TAG2ID, align_labels, decode_spans  # noqa: E402

DATA = os.path.join(HERE, "..", "data", "annotated", "gold_dev.jsonl")


def unit():
    # [CLS] Ahmet Yilmaz ' in [SEP]
    offs = [(0, 0), (0, 5), (6, 12), (12, 13), (13, 15), (0, 0)]
    ents = [{"start": 0, "end": 12, "label": "PATIENT_NAME"}]
    ids = align_labels(ents, offs)
    assert ids == [IGNORE, TAG2ID["B-PATIENT_NAME"], TAG2ID["I-PATIENT_NAME"], 0, 0, IGNORE], ids
    spans = decode_spans([0 if i == IGNORE else i for i in ids], offs)
    assert spans == [{"start": 0, "end": 12, "label": "PATIENT_NAME"}], spans
    # iki bitisik farkli varlik
    offs = [(0, 2), (2, 4)]
    ents = [{"start": 0, "end": 2, "label": "AGE"}, {"start": 2, "end": 4, "label": "DATE"}]
    ids = align_labels(ents, offs)
    assert decode_spans(ids, offs) == [{"start": 0, "end": 2, "label": "AGE"}, {"start": 2, "end": 4, "label": "DATE"}]
    # token varlik sinirini asarsa aralik tokena genisler
    offs = [(0, 7)]
    ents = [{"start": 0, "end": 5, "label": "PATIENT_NAME"}]
    assert decode_spans(align_labels(ents, offs), offs) == [{"start": 0, "end": 7, "label": "PATIENT_NAME"}]
    # varliksiz
    assert decode_spans([0, 0], [(0, 1), (1, 2)]) == []
    print("bio.py birim testleri GECTI")


def smoke():
    from tokenizers import BertWordPieceTokenizer
    from transformers import BertConfig, BertForTokenClassification, BertTokenizerFast
    from bio import TAGS

    texts = [json.loads(l)["text"] for l in open(DATA, encoding="utf-8") if l.strip()]
    with tempfile.TemporaryDirectory() as d:
        wp = BertWordPieceTokenizer(lowercase=False, strip_accents=False)
        wp.train_from_iterator(texts, vocab_size=4000, min_frequency=2)
        tok = BertTokenizerFast(tokenizer_object=wp._tokenizer if hasattr(wp, "_tokenizer") else wp,
                                unk_token="[UNK]", sep_token="[SEP]", pad_token="[PAD]",
                                cls_token="[CLS]", mask_token="[MASK]")
        assert tok.vocab_size > 1000, tok.vocab_size  # egitim gercekten calismis olmali
        tok.save_pretrained(d)
        cfg = BertConfig(vocab_size=tok.vocab_size, hidden_size=64, num_hidden_layers=2, num_attention_heads=2,
                         intermediate_size=128, max_position_embeddings=512, num_labels=len(TAGS))
        BertForTokenClassification(cfg).save_pretrained(d)
        out = os.path.join(d, "run")
        r = subprocess.run([sys.executable, os.path.join(HERE, "check_alignment.py"), "--tokenizer", d, "--out", os.path.join(out, "rt.jsonl")],
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-800:]
        print(r.stdout.split("\n\n")[0])
        print(r.stdout[r.stdout.index("Tur "):][:900])
        r = subprocess.run([sys.executable, os.path.join(HERE, "train_skeleton.py"), "--model", d, "--out", out,
                            "--n-train", "20", "--n-eval", "10", "--epochs", "1", "--batch-size", "4"],
                           capture_output=True, text=True)
        assert r.returncode == 0, r.stderr[-1500:]
        for f in ("run_info.json", "predictions.jsonl", "eval_gold.jsonl", "results.txt"):
            assert os.path.exists(os.path.join(out, f)), f
        info = json.load(open(os.path.join(out, "run_info.json")))
        print("run_info:", {k: info[k] for k in ("device", "parameters", "mean_epoch_seconds", "predict_ms_per_note")})
    print("uctan uca iskelet GECTI (rastgele agirlikli minik model; dogruluk anlamsiz, yalnizca yol dogrulandi)")


if __name__ == "__main__":
    unit()
    smoke()
