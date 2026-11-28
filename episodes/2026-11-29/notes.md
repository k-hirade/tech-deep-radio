# #010 ブラウザで Linux を動かすなら、まねるのはアプリのほうでいい（2026-11-29）

ブラウザのタブで本物の Linux カーネルを動かす unkernel が話題です。昔からあるブラウザの Linux は、パソコンを丸ごとエミュレートするものでした。ところが unkernel では、カーネルは WebAssembly に直接コンパイルされていて、まねしているのは上で動くアプリのほうだけです。今回は、どうしてそんな逆さまの形になったのかを考えます。

まず、カーネルが CPU に求めているもの（タスクの切り替え、タイマーの割り込み、メモリの仕切り）を確かめます。WebAssembly は安全のために、その三つをわざと取り上げた箱でした。そこに挑んだ Joel Severin さんの移植を見たあと、unkernel が JSPI でスタックを預けてタスクを切り替え、カーネルの中に置いた aarch64 のエミュレータで割り込みと MMU を作り直した仕組みをたどります。

後半は、JIT の工夫と、まだ残っている限界の話です。速いのはシステムコールと起動で、アプリの計算はネイティブに遠く及びません。数字の多くは作者自身の計測で、プロジェクトもまだ始まって二週間ほどです。

※ この台本はAI（Claude）の支援で作成しています。
※ 性能の数字（起動時間、システムコールの時間、JIT による速度向上など）は、unkernel の README にある作者自身の計測です。Trynix の数字は Farid Zakaria さんの計測で、比べている前後でビルドも CPU の種類も違います。
※ unkernel のユーザー空間が RISC-V から Arm に移った理由は、公開資料にははっきり書かれていません。台本では README に挙がっている利点だけを紹介しています。
※ 「インタプリタはネイティブの十倍くらい遅い」は、公表された命令数をもとに番組側でざっくり見積もったイメージです。
※ イメージをつかむため、厳密さを捨てて単純化して説明しています。

## 出典・参考
- unkernel（GitHub, README）: https://github.com/pithings/unkernel
- unkernel のカーネル設計メモ: https://github.com/pithings/unkernel/blob/main/.agents/kernel.md
- unkernel のカーネルのビルド手順: https://github.com/pithings/unkernel/blob/main/kernel/README.md
- Joel Severin「Port of Linux to WebAssembly」（LKML, 2025-11-01）: https://lwn.net/Articles/1044787/
- Joel Severin「linux-wasm」デモと解説: https://joelseverin.github.io/linux-wasm
- V8 ブログ「Introducing the WebAssembly JavaScript Promise Integration API」: https://v8.dev/blog/jspi
- V8 ブログ「WebAssembly JSPI has a new API」: https://v8.dev/blog/jspi-newapi
- Mozilla「Intent to ship: WebAssembly JS-Promise-Integration」: https://groups.google.com/a/mozilla.org/g/dev-platform/c/8cOxM-dWaNs
- 解説記事（dev.to）: https://dev.to/jamilxt/linux-compiled-to-webassembly-how-unkernel-works-and-how-to-try-it-22ec
- 解説記事（Sulat）: https://news.sulat.com/2026/11/28/unkernel-linux-browser/
- JSLinux（Fabrice Bellard）: https://bellard.org/jslinux/
- Emscripten（Wikipedia）: https://en.wikipedia.org/wiki/Emscripten

## クレジット
- 音声合成: AivisSpeech
- 解説（タカミ）: 阿井田 茂（CV：古山キリヲ）
- 聞き手（ユウ）: M2（Style-Bert-VITS2 付属モデル / CC BY-SA 4.0）
