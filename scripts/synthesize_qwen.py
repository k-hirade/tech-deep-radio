#!/usr/bin/env python3
"""台本（script_*.txt、1行1発言 "T|..." / "Y|..."）を Qwen3-TTS で1本の mp3 にする。

声は config/voices/（make_voices.py で作った参照音声）を毎回まねて読むので、回が変わっても同じ声になる。
合成済みの発言は work/ にキャッシュし、作り直さない（途中で止まっても続きから進む）。
使い方（Qwen3-TTS の venv で）: ~/opt/qwen3-tts/.venv/bin/python scripts/synthesize_qwen.py episodes/<ID>
"""
import argparse
import glob
import hashlib
import json
import os
import random
import subprocess
import sys

import numpy as np
import soundfile as sf
import torch
from qwen_tts import Qwen3TTSModel

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from synthesize import apply_readings, load_readings  # noqa: E402

MODEL = "Qwen/Qwen3-TTS-12Hz-1.7B-Base"
VOICES = os.path.join(ROOT, "config", "voices")
BATCH = 1  # まとめて作ると 8GB の GPU では満杯になって遅くなる（6 で 7.8GB）。1 なら約 4.6GB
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
    """暴走（同じ音の繰り返し・無音）を見分ける。日本語はおよそ毎秒4〜9字。"""
    sec = len(wav) / sr
    return 0.3 <= sec <= len(text) / 2.5 + 2.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("episode_dir")
    ap.add_argument("--bitrate", default="48k")
    ap.add_argument("--batch", type=int, default=BATCH)
    args = ap.parse_args()

    with open(os.path.join(VOICES, "voices.json"), encoding="utf-8") as f:
        voices = json.load(f)
    readings = load_readings()
    lines = load_lines(args.episode_dir)
    work = os.path.join(args.episode_dir, "work")
    os.makedirs(work, exist_ok=True)

    items = []  # (speaker, spoken, wav_path)
    for speaker, text in lines:
        spoken = apply_readings(text, readings)
        key = hashlib.sha1(json.dumps(["qwen3", MODEL, voices[speaker], spoken],
                                      ensure_ascii=False).encode()).hexdigest()[:12]
        items.append((speaker, spoken, os.path.join(work, f"q_{key}.wav")))

    todo = [it for it in items if not os.path.exists(it[2])]
    print(f"{len(items)}発言（未合成 {len(todo)}）", flush=True)
    if todo:
        model = Qwen3TTSModel.from_pretrained(MODEL, device_map="cuda:0", dtype=torch.bfloat16)
        prompts = {s: model.create_voice_clone_prompt(ref_audio=os.path.join(VOICES, f"{s}.wav"),
                                                      ref_text=voices[s]["text"]) for s in voices}
        done = 0
        for speaker in sorted({it[0] for it in todo}):
            group = sorted((it for it in todo if it[0] == speaker), key=lambda it: len(it[1]))
            for b in range(0, len(group), args.batch):
                batch = group[b:b + args.batch]
                for attempt in range(TRIES):
                    pending = [it for it in batch if not os.path.exists(it[2])]
                    if not pending:
                        break
                    torch.manual_seed(1000 * attempt + b)
                    wavs, sr = model.generate_voice_clone(
                        text=[it[1] for it in pending], language="Japanese",
                        voice_clone_prompt=prompts[speaker] * len(pending),
                        max_new_tokens=max(60, max(len(it[1]) for it in pending) * 6))
                    for it, wav in zip(pending, wavs):
                        wav = np.asarray(wav, dtype=np.float32)
                        if plausible(wav, sr, it[1]) or attempt == TRIES - 1:
                            sf.write(it[2], wav, sr)
                            if not plausible(wav, sr, it[1]):
                                print(f"注意: 長さが不自然なまま採用 {it[1][:30]}", flush=True)
                done += len(batch)
                print(f"{done}/{len(todo)}", flush=True)
        del model
        torch.cuda.empty_cache()

    rnd = random.Random(os.path.basename(os.path.normpath(args.episode_dir)))
    buf, prev, sr = [], None, None
    for speaker, _, path in items:
        wav, sr_i = sf.read(path, dtype="float32")
        if sr is None:
            sr = sr_i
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
