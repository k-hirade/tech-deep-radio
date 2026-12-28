# ふかぼりテックラジオ

その日いちばん話題になった技術トピックを1つ選び、ニュースではなく「技術そのもの」を2人の掛け合いで約40分深掘りするポッドキャストを、毎朝自動で作る。追加費用0円が前提。

台本の書き方は `docs/format.md` を参照。

## 構成（予定）
1. 05:00 Claude Code のルーティン: トピック選定 → 調査 → 台本（`episodes/<日付>/script_*.txt`）と概要欄（`notes.md`）を作ってコミット
2. WSL の GPU で Irodori-TTS による音声合成 → mp3（失敗したときは AivisSpeech で作り直す）
3. Cloudflare R2（`podcast.hiradekeishi.com`）に mp3 と RSS を公開
4. スマホのポッドキャストアプリで RSS を購読し、自動ダウンロードしてオフラインで聴く

## 台本の書式
1行1発言。`T|` は解説役（タカミ）、`Y|` は聞き手（ユウ）。

## ローカルで音声を作る
```bash
# AivisSpeech Engine を localhost:10101 で起動しておく
python3 scripts/synthesize.py episodes/2026-11-21
```
英単語の読み方は `config/readings.json` に足していく。

## 音声合成（Irodori-TTS v5 Small）
2026-12-28 の回から、[Irodori-TTS v5 Small](https://huggingface.co/Aratako/Irodori-TTS-v5-Small)（MIT）で合成する。

- 環境: `~/opt/irodori-tts`（公式リポジトリを clone して `uv sync --extra cu128`）。モデルは `~/.cache/huggingface`
- 声: `config/voices/irodori/T.wav`・`Y.wav` が2人のお手本。タカミは Voice caption（声の説明文）で作った声、ユウはモデルの公式サンプル `design_3.wav`。お手本の雑音やこもりは合成結果にそのまま出るので、替えるときは `scripts/make_voices_irodori.py` の測定値（HNR・帯域）を見て、耳でも確かめる
- mp3 は 96kbps（48kbps では 12kHz より上が消える）。1回分は約32MB
- `scripts/synthesize_irodori.py`: 参照音声をまねて、1発言ずつ読む（CUDA graph は、発言の長さが変わるたびに準備し直して遅くなるので切っている）。発言の間は少し揺らす。合成済みの発言は `work/i_*.wav` にキャッシュ
- `daily.py` は失敗するか120分を超えたら、AivisSpeech Engine を起動して作り直し（終わったら止める）、notes.md のクレジットも合わせて書き換える
- `FUKABORI_TTS=aivis` で AivisSpeech、`FUKABORI_TTS=qwen` で Qwen3-TTS（2026-12-25〜27 の回で使った。`scripts/synthesize_qwen.py`、声は `config/voices/`）に切り替えられる

```bash
~/opt/irodori-tts/.venv/bin/python scripts/synthesize_irodori.py episodes/2026-12-28   # 手で1回分を合成
```

## WSL での毎朝の自動実行
音声合成は GitHub Actions ではなく、WSL の GPU（RTX 5060）で行う。40分の回が約3分でできる。

- エンジン: `~/opt/aivisspeech/`（Linux 版 1.2.0）。CUDA 12 / cuDNN 9 は同じフォルダの venv に pip で入れ、`start.sh` が `LD_LIBRARY_PATH` に通す（sudo 不要）。
- 声モデル（`.aivmx`）は `~/.local/share/AivisSpeech-Engine/Models/` に置く。リポジトリは公開なのでコミットしない。
- systemd ユーザーユニット（`~/.config/systemd/user/`）:
  - `aivisspeech.service`: 予備のエンジン。ふだんは止めておき、`daily.py` が必要なときだけ起動する
  - `fukabori-daily.timer`: 毎朝 05:00 に `fukabori-daily.service` を動かす。PC が止まっていて逃した場合は、次に起動したときに動く
- `scripts/daily.py`: `prompts/daily.md` を使って `claude -p` に台本を書かせる → 書式と字数を確かめる → 音声を作る → コミットして push。止まっても、再実行すれば続きから進む。ログは `logs/<日付>.log`。

## テーマの指定
`requests/<日付>.md` にテーマを書いておくと、その日の回は話題選びをせずにそのテーマで作る（詳しくは `requests/README.md`）。GitHub の画面やスマホからファイルを作っても、朝5時の `git pull` で反映される。同じ日の2本目は `2026-11-22-2` のように番号付きの ID で作る（`python3 scripts/daily.py --date 2026-11-22-2`）。

## 公開（Cloudflare R2）
Pages は使わず、R2 バケット `fukabori-radio` に置いて `podcast.hiradekeishi.com` で公開している（無料枠: 保存10GB、転送量は無料）。

- 購読用の URL: **https://podcast.hiradekeishi.com/feed.xml**
- トップページ: https://podcast.hiradekeishi.com/ 。R2 は `/` に index.html を返さないので、Worker `fukabori-top`（`worker/`）が `podcast.hiradekeishi.com/*` を受け、`/` で index.html を返し、`/index.html` は `/` に 301 で転送する。それ以外（mp3・feed.xml など）は R2 へ素通し。変更したら `cd worker && npx wrangler@4 deploy`。ダッシュボードのルールは使っていない
- バケットの中身: `index.html` / `feed.xml` / `cover.jpg` / `episodes/<日付>.mp3`
- `scripts/publish.py`: `episodes/*/notes.md` と mp3 から RSS を作り、まだ上げていない mp3 とカバー、RSS を wrangler で上げる。`daily.py` の最後で呼ばれる
- 番組名・説明は `config/podcast.json`
- wrangler は `npx wrangler@4 login` でログインした状態を使う（トークンは自動で更新される）

```bash
python3 scripts/publish.py --dry-run                    # work/feed.xml を作るだけ
python3 scripts/daily.py --date 2026-11-22 --no-push --no-publish   # 手で1回分を作る
systemctl --user list-timers fukabori-daily.timer      # 次に動く時刻
journalctl --user -u aivisspeech -f                    # エンジンのログ
```

## 声とクレジット
2026-12-24 までの回（AivisSpeech）:
- 解説: 阿井田 茂（Calm）CV：古山キリヲ / ACML 1.0
- 聞き手: M2（Style-Bert-VITS2 付属の男性モデル）/ CC BY-SA 4.0
- 音声合成: AivisSpeech
2026-12-28 からの回（Irodori-TTS）:
- 音声合成: Irodori-TTS v5 Small（Aratako / MIT）
- タカミの声: Irodori-TTS の Voice caption で作った声
- ユウの声: 2026-12-28 の回は Voice caption で作った声、2026-12-29 からは Irodori-TTS v5 Small の公式サンプル（design_3 / MIT）

2026-12-25〜27 の回（Qwen3-TTS）:
- 音声合成: Qwen3-TTS（Alibaba Qwen / Apache-2.0）
- タカミ・ユウの声: Qwen3-TTS の VoiceDesign で作った声
