#!/usr/bin/env python3
"""台本（script_*.txt、1行1発言 "T|..." / "Y|..."）を Irodori-TTS v5 Small で1本の mp3 にする。

声は config/voices/irodori/（make_voices_irodori.py で作った参照音声）を毎回まねて読むので、回が変わっても同じ声になる。
合成済みの発言は work/ にキャッシュし、作り直さない（途中で止まっても続きから進む）。
使い方: ~/opt/irodori-tts/.venv/bin/python scripts/synthesize_irodori.py episodes/<ID>
"""
import argparse
import glob
import hashlib
import json
import os
import random
import subprocess
import sys
import time

import numpy as np
import soundfile as sf
import torch

# モデルは取得済みのものを使い、毎朝の合成をネットの調子に左右されないようにする（取得し直すときは HF_HUB_OFFLINE=0）
os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("IRODORI_AUTOTUNE", "off")
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.environ.get("IRODORI_DIR", os.path.expanduser("~/opt/irodori-tts")))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from irodori_tts.inference_runtime import (InferenceRuntime, RuntimeKey, SamplingRequest,  # noqa: E402
                                           download_hf_checkpoint)
from synthesize import apply_readings, load_readings  # noqa: E402

REPO = "Aratako/Irodori-TTS-v5-Small"
VOICES = os.path.join(ROOT, "config", "voices", "irodori")
BATCH = 1  # 4 では GPU のメモリ（8GB）がほぼ埋まった
TRIES = 3
# 発言と発言の間（秒）。毎回同じ長さだと機械っぽいので、範囲の中で揺らす
GAP_SAME = (0.12, 0.28)
GAP_SWITCH = (0.18, 0.42)


def load_lines(ep_dir):
    lines = []
    for path in sorted(glob.glob(os.path.join(ep_dir, "script_*.txt"))):
        with open(path, encoding="utf-8") as f:
            for raw in f:
                raw = raw.strip()
                if raw:
                    speaker, text = raw.split("|", 1)
                    lines.append((speaker, text))
    return lines


def plausible(wav, sr, text):
    """無音や、長さがおかしい音声を見分ける。"""
    sec = len(wav) / sr
    return 0.3 <= sec <= len(text) / 2.5 + 3.0 and np.isfinite(wav).all() and np.abs(wav).max() > 0.02


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode_dir")
    ap.add_argument("--bitrate", default="48k")
    ap.add_argument("--batch", type=int, default=BATCH)
    args = ap.parse_args()

    with open(os.path.join(VOICES, "voices.json"), encoding="utf-8") as f:
        voices = json.load(f)
    readings = load_readings()
    work = os.path.join(args.episode_dir, "work")
    os.makedirs(work, exist_ok=True)

    items = []  # (speaker, spoken, wav_path)
    for speaker, text in load_lines(args.episode_dir):
        # 角かっこはタグとして解釈されるので、台本の中のものは普通のかっこにする
        spoken = apply_readings(text, readings).translate(str.maketrans("[]<>", "（）〈〉"))
        key = hashlib.sha1(json.dumps(["irodori", REPO, voices[speaker], spoken],
                                      ensure_ascii=False).encode()).hexdigest()[:12]
        items.append((speaker, spoken, os.path.join(work, f"i_{key}.wav")))

    todo = list({it[2]: it for it in items if not os.path.exists(it[2])}.values())
    print(f"{len(items)}発言（未合成 {len(todo)}）", flush=True)
    if todo:
        rt = InferenceRuntime.from_key(RuntimeKey(
            checkpoint=download_hf_checkpoint(REPO), model_device="cuda", model_precision="fp16",
            codec_device="cuda", codec_precision="fp16"))
        torch.cuda.empty_cache()  # 読み込みで使った分を返す
        started, done, made = time.time(), 0, 0.0
        for speaker in sorted({it[0] for it in todo}):
            v = voices[speaker]
            group = sorted((it for it in todo if it[0] == speaker), key=lambda it: len(it[1]))
            for b in range(0, len(group), args.batch):
                pending = group[b:b + args.batch]
                for attempt in range(TRIES):
                    results = rt.synthesize_batch([SamplingRequest(
                        text=v["tag"] + it[1], ref_wav=os.path.join(VOICES, f"{speaker}.wav"),
                        style_caption=v["style"], t_schedule_mode="nonuniform",
                        # 発言の長さが変わるたびに準備し直すので、短い発言が続く台本ではかえって遅い
                        rf_cuda_graph=False,
                        seed=int(os.path.basename(it[2])[2:9], 16) + attempt) for it in pending])
                    retry = []
                    for it, r in zip(pending, results):
                        wav = r.audio.float().cpu().numpy().reshape(-1)
                        good = plausible(wav, r.sample_rate, it[1])
                        if not good and attempt < TRIES - 1:
                            retry.append(it)
                            continue
                        if not good:
                            print(f"注意: 音声が不自然なまま採用 {it[1][:30]}", flush=True)
                        # 書きかけのファイルをキャッシュと間違えないよう、書き終えてから名前を付ける
                        tmp = it[2] + ".tmp"
                        sf.write(tmp, wav, r.sample_rate, format="WAV")
                        os.replace(tmp, it[2])
                        made += len(wav) / r.sample_rate
                    pending = retry
                    if not pending:
                        break
                done += len(group[b:b + args.batch])
                print(f"{done}/{len(todo)}", flush=True)
        el = time.time() - started
        print(f"音声 {made:.0f}秒を {el:.0f}秒で合成（{el / made:.2f}倍）、"
              f"GPU 最大 {torch.cuda.max_memory_reserved() / 2**30:.1f}GB", flush=True)

    rnd = random.Random(os.path.basename(os.path.normpath(args.episode_dir)))
    buf, prev, sr = [], None, None
    for speaker, _, path in items:
        wav, sr = sf.read(path, dtype="float32")
        if prev is not None:
            lo, hi = GAP_SAME if prev == speaker else GAP_SWITCH
            buf.append(np.zeros(int(sr * rnd.uniform(lo, hi)), dtype=np.float32))
        buf.append(wav.reshape(-1))
        prev = speaker
    joined = os.path.join(work, "joined.wav")
    sf.write(joined, np.concatenate(buf), sr)
    out = os.path.join(args.episode_dir, "episode.mp3")
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-i", joined,
                    "-af", "loudnorm=I=-16:TP=-1.5:LRA=11", "-ac", "1", "-ar", "44100",
                    "-b:a", args.bitrate, out], check=True)
    print(out)


if __name__ == "__main__":
    main()
