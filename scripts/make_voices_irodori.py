#!/usr/bin/env python3
"""タカミとユウの声の候補を Irodori-TTS v5 の Voice caption で作り、選んだものを config/voices/irodori/ に固定する。

毎回の合成（synthesize_irodori.py）は固定した声をまねて読み、お手本の雑音やこもりもそのまま引き継ぐ。
HNR（声に対する雑音の少なさ。7dB 以上が目安）と帯域（公式サンプルは 2-4k が -10〜-16、4-8k が -10〜-23）を見て、
最後は耳で選ぶ。説明文は簡潔にし、文章にタグを入れない（盛り込みすぎると雑音が出やすい）。
使い方（~/opt/irodori-tts/.venv/bin/python で）:
  scripts/make_voices_irodori.py T --seeds 6                 # 候補を work/voices-irodori/new/ に作る
  scripts/make_voices_irodori.py --pick T=<wav> Y=<wav>      # 選んだ wav に差し替える（以後の回の声が変わる）
"""
import argparse
import json
import os
import shutil
import sys

import librosa
import numpy as np
import soundfile as sf

os.environ.setdefault("IRODORI_AUTOTUNE", "off")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("IRODORI_DIR", os.path.expanduser("~/opt/irodori-tts")))
OUT = os.path.join(ROOT, "config", "voices", "irodori")
CAND = os.path.join(ROOT, "work", "voices-irodori", "new")
REPO = "Aratako/Irodori-TTS-v5-Small"
VOICES = {
    "T": {
        "caption": "A deep, low-pitched adult masculine voice with warm chest resonance and a smooth, clear texture.",
        "style": "落ち着いた親しみやすい会話。自然な抑揚で、明瞭に話す。",
        "tag": "[calm, warm, conversational]",
        "text": "いや、これ、調べていて本当にびっくりしたんですよ。普段なにげなく使っているものの中に、"
                "こんな工夫が隠れていたなんて。今日はその話を、順番にゆっくりしていきますね。",
    },
    "Y": {
        "caption": "明るく澄んだ響きを持つ、やや高めの若い男性の声。濁りのない、なめらかでクリアな質感。",
        "style": "明るく親しみやすい会話。自然な抑揚で、はきはきと話す。",
        "tag": "[cheerful, conversational]",
        "text": "えっ、そうなんですか。毎日使っているのに、一度も考えたことがなかったです。"
                "でもそれって、どうやって確かめたんですか。続きを聞かせてください。",
    },
}


def measure(path):
    y, sr = librosa.load(path, sr=None)
    x = librosa.resample(y, orig_sr=sr, target_sr=16000)
    f0 = librosa.pyin(x, fmin=60, fmax=400, sr=16000)[0]
    # HNR: 声の大きい区間の自己相関のピークから求める（窓の影響は割り戻す）
    n = 1024
    win = np.hanning(n)

    def autocorr(v):
        a = np.fft.irfft(np.abs(np.fft.rfft(v, 2 * n)) ** 2)
        return a / a[0]
    frames = librosa.util.frame(x, frame_length=n, hop_length=256).T
    e = (frames ** 2).mean(1)
    peaks = [np.clip((autocorr(f * win) / (autocorr(win) + 1e-9))[50:230].max(), 1e-3, 0.9999)
             for f in frames[e > np.median(e)]]
    p = np.abs(librosa.stft(y, n_fft=2048)) ** 2
    en = p.sum(0)
    p = p[:, en > np.percentile(en, 40)].mean(1)
    fr = librosa.fft_frequencies(sr=sr, n_fft=2048)
    band = {f"{lo // 1000}-{hi // 1000}k": round(float(10 * np.log10(p[(fr >= lo) & (fr < hi)].sum() / p.sum() + 1e-12)))
            for lo, hi in ((2000, 4000), (4000, 8000), (8000, 12000))}
    return {"pitch_hz": round(float(np.nanmedian(f0))),
            "hnr_db": round(float(np.median([10 * np.log10(r / (1 - r)) for r in peaks])), 1),
            "band_db": band, "seconds": round(len(y) / sr, 1)}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("speaker", nargs="?", choices=list(VOICES))
    ap.add_argument("--seeds", type=int, default=6)
    ap.add_argument("--pick", nargs="+", default=[], metavar="T=wav")
    args = ap.parse_args()
    if args.pick:
        path = os.path.join(OUT, "voices.json")
        with open(path, encoding="utf-8") as f:
            voices = json.load(f)
        for p in args.pick:
            s, wav = p.split("=", 1)
            shutil.copyfile(wav, os.path.join(OUT, f"{s}.wav"))
            voices[s] = {"source": os.path.basename(wav), "style": VOICES[s]["style"], "tag": VOICES[s]["tag"],
                         **measure(wav)}
            print("採用", s, voices[s])
        with open(path, "w", encoding="utf-8") as f:
            json.dump(voices, f, ensure_ascii=False, indent=2)
            f.write("\n")
        return
    if not args.speaker:
        ap.error("T か Y、または --pick を指定する")
    from irodori_tts.inference_runtime import (InferenceRuntime, RuntimeKey, SamplingRequest,
                                               download_hf_checkpoint)
    os.makedirs(CAND, exist_ok=True)
    rt = InferenceRuntime.from_key(RuntimeKey(
        checkpoint=download_hf_checkpoint(REPO), model_device="cuda", model_precision="fp16",
        codec_device="cuda", codec_precision="fp16"))
    v = VOICES[args.speaker]
    for seed in range(1, args.seeds + 1):
        r = rt.synthesize(SamplingRequest(text=v["text"], voice_caption=v["caption"], style_caption=v["style"],
                                          rf_cuda_graph=False, seed=seed))
        wav = os.path.join(CAND, f"{args.speaker}_{seed}.wav")
        sf.write(wav, r.audio.float().cpu().numpy().reshape(-1), r.sample_rate)
        print(wav, measure(wav), flush=True)


if __name__ == "__main__":
    main()
