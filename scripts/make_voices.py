#!/usr/bin/env python3
"""タカミとユウの声を Qwen3-TTS の VoiceDesign で作り、config/voices/ に固定する（最初に1回だけ）。

声は説明文から作るので、回ごとに声が変わらないように、作った音声を「参照音声」として保存し、
毎回の合成（synthesize_qwen.py）はそれをまねて読む。2人の高さがはっきり違う候補を、声の高さを測って選ぶ。
使い方（Qwen3-TTS の venv で）: ~/opt/qwen3-tts/.venv/bin/python scripts/make_voices.py [--force]
"""
import argparse
import json
import os

import librosa
import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "config", "voices")
SPEAKERS = {
    "T": {
        "instruct": "35歳くらいの男性。低めで落ち着いた、深みのある声。知的で温かく、楽しそうに友達と雑談する口調。",
        "text": "いや、これ調べてて本当にびっくりしたんですよ。普段なにげなく使ってるものの中に、こんな工夫が隠れてたなんて。今日はその話をじっくりしたいんです。",
        "pitch": (90, 135),  # 声の高さの中央値（Hz）の許容範囲
    },
    "Y": {
        "instruct": "25歳くらいの若い男性。明るく澄んだ、やや高めの男性の声。女性の声ではない。好奇心旺盛で、くだけた口調でよく笑う。",
        "text": "えっ、そうなんですか。全然知らなかったです。でもそれって、どうやって確かめたんですか。ちょっと信じられないなあ。",
        "pitch": (145, 190),
    },
}
MIN_GAP = 30  # 2人の高さの差（Hz）
SEEDS = range(1, 9)


def median_pitch(wav, sr):
    y = librosa.resample(np.asarray(wav, dtype=np.float32), orig_sr=sr, target_sr=16000)
    f0, _, _ = librosa.pyin(y, fmin=60, fmax=400, sr=16000)
    f0 = f0[~np.isnan(f0)]
    return float(np.median(f0)) if len(f0) else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--force", action="store_true", help="既にあっても作り直す")
    args = ap.parse_args()
    meta_path = os.path.join(OUT, "voices.json")
    if os.path.exists(meta_path) and not args.force:
        print("config/voices は作成済み（作り直すなら --force）")
        return
    os.makedirs(OUT, exist_ok=True)
    model = Qwen3TTSModel.from_pretrained("Qwen/Qwen3-TTS-12Hz-1.7B-VoiceDesign",
                                          device_map="cuda:0", dtype=torch.bfloat16)
    chosen = {}
    for spk, cfg in SPEAKERS.items():
        lo, hi = cfg["pitch"]
        center = (lo + hi) / 2
        best = None
        for seed in SEEDS:
            torch.manual_seed(seed)
            wavs, sr = model.generate_voice_design(text=cfg["text"], instruct=cfg["instruct"], language="Japanese")
            wav = np.asarray(wavs[0])
            dur = len(wav) / sr
            p = median_pitch(wav, sr)
            rate = len(cfg["text"]) / dur  # 1秒あたりの字数。遅すぎる・速すぎる声は外す
            ok = lo <= p <= hi and 5.0 <= rate <= 7.5
            if spk == "Y" and "T" in chosen:
                ok = ok and p - chosen["T"]["pitch_hz"] >= MIN_GAP
            print(f"{spk} seed={seed} pitch={p:.0f}Hz dur={dur:.1f}s rate={rate:.1f} {'OK' if ok else ''}", flush=True)
            if ok and (best is None or abs(p - center) < abs(best[0] - center)):
                best = (p, seed, wav, sr, dur)
        if best is None:
            raise SystemExit(f"{spk}: 条件に合う声ができなかった（SPEAKERS の説明か範囲を見直す）")
        p, seed, wav, sr, dur = best
        sf.write(os.path.join(OUT, f"{spk}.wav"), wav, sr)
        chosen[spk] = {"instruct": cfg["instruct"], "text": cfg["text"], "seed": seed,
                       "pitch_hz": round(p), "seconds": round(dur, 1)}
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(chosen, f, ensure_ascii=False, indent=2)
    print(json.dumps(chosen, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
