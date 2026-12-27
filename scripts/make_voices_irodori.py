#!/usr/bin/env python3
"""タカミとユウの声を Irodori-TTS v5 の Voice caption で作り、config/voices/irodori/ に固定する（最初に1回だけ）。

同じ説明文でも seed ごとに違う声になるので、候補を並べて作り、高さ・話す速さ・雑音の少なさを測って選ぶ。
毎回の合成（synthesize_irodori.py）は、固定した声をまねて読む。候補は work/voices-irodori/ に残る。
使い方: ~/opt/irodori-tts/.venv/bin/python scripts/make_voices_irodori.py            # 候補を作って自動で選ぶ
        ~/opt/irodori-tts/.venv/bin/python scripts/make_voices_irodori.py --pick T=3 Y=5   # 候補の番号で選び直す
"""
import argparse
import json
import os
import re
import shutil
import sys

import librosa
import numpy as np

os.environ.setdefault("IRODORI_AUTOTUNE", "off")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("IRODORI_DIR", os.path.expanduser("~/opt/irodori-tts")))
OUT = os.path.join(ROOT, "config", "voices", "irodori")
CAND = os.path.join(ROOT, "work", "voices-irodori")
REPO = "Aratako/Irodori-TTS-v5-Small"

# 参照音声の話し方は合成結果にも引き継がれるので、番組と同じ「雑談の口調」で話させる
VOICES = {
    "T": {
        "caption": "低い音域の、落ち着いた成人男性の声。深く胸に響く、厚みと温かみのある響きで、滑らかで明瞭。",
        "style": "友達に面白い話を聞かせるような、親しみやすく落ち着いた会話。低めの声のまま、自然な抑揚で明瞭に話す。",
        "tag": "[calm, warm, conversational]",
        "text": "[calm, warm, conversational]いや、これ、調べていて本当にびっくりしたんですよ。普段なにげなく使っているものの中に、"
                "こんな工夫が隠れていたなんて。[soft breathy chuckle]最初は、そんなに難しい話じゃないだろうと思っていたんです。"
                "でも、作った人の話を読んでみたら、失敗の連続で。[brief pause]今日はその話を、順番にゆっくりしていきますね。",
        "pitch": (85, 125),
    },
    "Y": {
        "caption": "明るく軽やかな響きを持つ、やや高めの若い男性の声。濁りのない、なめらかで澄んだ質感。",
        "style": "好奇心いっぱいの、くだけた明るい会話。弾むようなリズムで、抑揚を豊かに話す。",
        "tag": "[cheerful, conversational]",
        "text": "[cheerful, conversational]えっ、そうなんですか。全然知らなかったです。[light chuckle]毎日使っているのに、"
                "一度も考えたことがなかったな。でもそれって、どうやって確かめたんですか。目で見てもわからないですよね。"
                "[brief pause]あ、もしかして、中を開けてみたとか。うわあ、気になるなあ。続きを聞かせてください。",
        "pitch": (160, 210),
    },
}


def measure(wav, sr, text):
    y = librosa.resample(wav, orig_sr=sr, target_sr=16000)
    f0, _, _ = librosa.pyin(y, fmin=60, fmax=400, sr=16000)
    f0 = f0[~np.isnan(f0)]
    db = librosa.amplitude_to_db(librosa.feature.rms(y=y)[0] + 1e-7)
    chars = len(re.sub(r"\[.*?\]", "", text))
    return {"pitch_hz": round(float(np.median(f0))), "seconds": round(len(wav) / sr, 1),
            "rate": round(chars / (len(wav) / sr), 1),
            "snr_db": round(float(np.percentile(db, 90) - np.percentile(db, 3)))}


def choose(speaker, cands):
    lo, hi = VOICES[speaker]["pitch"]
    ok = [c for c in cands if lo <= c["pitch_hz"] <= hi and 5.0 <= c["rate"] <= 8.5]
    if not ok:
        sys.exit(f"{speaker}: 条件に合う候補がない（--seeds を増やす）")
    # 雑音の少なさ（50dB で頭打ち）を優先し、同じなら高さが範囲の中央に近いもの
    return max(ok, key=lambda c: (min(c["snr_db"], 50) // 5, -abs(c["pitch_hz"] - (lo + hi) / 2)))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, default=6)
    ap.add_argument("--pick", nargs="*", default=[], help="T=3 のように候補の番号で選ぶ")
    ap.add_argument("--only", choices=list(VOICES), help="片方だけ作り直す")
    args = ap.parse_args()
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(CAND, exist_ok=True)
    index = os.path.join(CAND, "candidates.json")
    if args.pick:
        with open(index, encoding="utf-8") as f:
            cands = json.load(f)
        current = os.path.join(OUT, "voices.json")
        chosen = {}
        if os.path.exists(current):
            with open(current, encoding="utf-8") as f:
                chosen = json.load(f)
        picks = {k: next(c for c in cands[k] if c["seed"] == int(v)) for k, v in (p.split("=") for p in args.pick)}
    else:
        from irodori_tts.inference_runtime import (InferenceRuntime, RuntimeKey, SamplingRequest,
                                                   download_hf_checkpoint, save_wav)
        rt = InferenceRuntime.from_key(RuntimeKey(
            checkpoint=download_hf_checkpoint(REPO), model_device="cuda", model_precision="fp16",
            codec_device="cuda", codec_precision="fp16"))
        cands, chosen = {}, {}
        if args.only:
            with open(index, encoding="utf-8") as f:
                cands = json.load(f)
            with open(os.path.join(OUT, "voices.json"), encoding="utf-8") as f:
                chosen = json.load(f)
        targets = [args.only] if args.only else list(VOICES)
        for s in targets:
            v = VOICES[s]
            cands[s] = []
            for seed in range(1, args.seeds + 1):
                r = rt.synthesize(SamplingRequest(text=v["text"], voice_caption=v["caption"],
                                                  style_caption=v["style"], rf_cuda_graph=False,
                                                  seed=seed))
                save_wav(os.path.join(CAND, f"{s}_{seed}.wav"), r.audio, r.sample_rate)
                wav = r.audio.float().cpu().numpy().reshape(-1)
                cands[s].append({"seed": seed, **measure(wav, r.sample_rate, v["text"])})
                print(s, cands[s][-1], flush=True)
        with open(index, "w", encoding="utf-8") as f:
            json.dump(cands, f, ensure_ascii=False, indent=1)
        picks = {s: choose(s, cands[s]) for s in targets}
    for s, c in picks.items():
        shutil.copy(os.path.join(CAND, f"{s}_{c['seed']}.wav"), os.path.join(OUT, f"{s}.wav"))
        v = VOICES[s]
        chosen[s] = {"caption": v["caption"], "style": v["style"], "tag": v["tag"], "text": v["text"], **c}
        print("採用", s, c)
    with open(os.path.join(OUT, "voices.json"), "w", encoding="utf-8") as f:
        json.dump(chosen, f, ensure_ascii=False, indent=2)
        f.write("\n")


if __name__ == "__main__":
    main()
