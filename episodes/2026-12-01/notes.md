# #012 「見ていない」と証明するために、何も知らない人を雇った（2026-12-01）

よそのソフトと同じように動くものを、中身を見ずに作る「クリーンルーム設計」の話です。きっかけは、Hacker News で話題になった Nvdriver という、NVIDIA の GPU 向けの Rust 製 Linux カーネルドライバでした。「クリーンルームで作った」とうたう一方で、AI エージェント向けの指示書には公式ドライバを逆コンパイルする手順が書かれていて、コメント欄で大きな議論になりました。

前半は、1980年代の IBM PC の互換機づくりで、Compaq や Phoenix が「調べる人」と「書く人」を分けた話や、NEC の V20 をめぐるインテルとの裁判で、何も知らない技術者が十五日で書いたマイクロコードが証拠になった話をたどります。クリーンルームはコードを書く方法というより、「この人はこれしか知らなかった」という記録を残す仕組みだった、というのが今回の軸です。

後半は、nouveau がレジスタの読み書きを外から観察してきたやり方、GSP の登場で境目が移ったこと、Rust で書かれた Nova のこと、そして AI が書き手になったとき「何を見たか」の記録が作れなくなる問題を、chardet の書き直し騒ぎとあわせて考えます。

※ この台本はAI（Claude）の支援で作成しています。
※ 題材には、Anthropic の Claude Code を使って書き直された chardet の件が含まれます。また Nvdriver のリポジトリには CLAUDE.md がありますが、どの AI をどこまで使ったかは明記されていません。番組を作る側も Claude を使っているため、当事者に近い立場であることをお断りしておきます。
※ Nvdriver の性能や動作確認の数字は、作者による自己申告です。実機で確かめられているのは V100 だけで、ほかの世代はエミュレータ上での確認とされています。
※ AI で書き直したコードをクリーンルームと言えるか、ライセンスを変えられるかについては、判決は出ておらず、まだ主張の段階です。chardet の issue を立てたのが Mark Pilgrim 本人かどうかも、確認されていません。
※ Compaq の BIOS の費用や期間、Phoenix の書き手の経歴などは、当事者のインタビューや二次情報によるものです。
※ 法律の話は、イメージをつかむため大きく単純化しています。個別の判断は専門家に確認してください。
※ イメージをつかむため、厳密さを捨てて単純化して説明しています。

## 出典・参考
- Nvdriver（GitHub）: https://github.com/QuixiAI/nvdriver
- Nvdriver の AGENTS.md: https://github.com/QuixiAI/nvdriver/blob/master/AGENTS.md
- Hacker News の議論: https://news.ycombinator.com/item?id=50698903
- Wikipedia「Clean-room design」: https://en.wikipedia.org/wiki/Clean-room_design
- Wikipedia「Phoenix Technologies」: https://en.wikipedia.org/wiki/Phoenix_Technologies
- Wikipedia「Compaq」: https://en.wikipedia.org/wiki/Compaq
- Internet History Podcast（Rod Canion へのインタビュー）: https://www.internethistorypodcast.com/?p=444
- Computerworld（リバースエンジニアリングの解説, 2001）: https://www.computerworld.com/article/2585652/reverse-engineering.html
- Apple Computer, Inc. v. Franklin Computer Corp.: https://en.wikipedia.org/wiki/Apple_Computer,_Inc._v._Franklin_Computer_Corp.
- The Chip Letter（インテル対 NEC の V20 裁判）: https://thechipletter.substack.com/p/intel-vs-nec-the-case-of-the-v20s
- Computer History Museum, Gary Davidian のオーラルヒストリー: https://www.computerhistory.org/collections/catalog/102740488
- Sega v. Accolade: https://en.wikipedia.org/wiki/Sega_v._Accolade
- Sony Computer Entertainment v. Connectix: https://en.wikipedia.org/wiki/Sony_Computer_Entertainment,_Inc._v._Connectix_Corp.
- Google LLC v. Oracle America（米最高裁判決）: https://www.supremecourt.gov/opinions/20pdf/18-956_d18f.pdf
- 17 U.S.C. §102: https://www.law.cornell.edu/uscode/text/17/102
- 文化庁「平成30年著作権法改正」: https://www.bunka.go.jp/seisaku/chosakuken/hokaisei/h30_hokaisei/
- nouveau: https://nouveau.freedesktop.org/
- REnouveau: https://nouveau.freedesktop.org/REnouveau.html
- Linux カーネル文書「mmiotrace」: https://docs.kernel.org/trace/mmiotrace.html
- LWN「The state of Nouveau, part I」: https://lwn.net/Articles/269558/
- LWN（GSP ファームウェアをめぐる記事, 2023）: https://lwn.net/Articles/953144
- NVIDIA「NVIDIA Releases Open-Source GPU Kernel Modules」: https://developer.nvidia.com/blog/nvidia-releases-open-source-gpu-kernel-modules
- NVIDIA ドライバ README「Open Linux Kernel Modules」: https://download.nvidia.com/XFree86/Linux-x86_64/595.84/README/kernel_open.html
- Linux カーネル文書「nova」: https://docs.kernel.org/gpu/nova/index.html
- Asahi Linux「Tales of the M1 GPU」: https://asahilinux.org/2022/11/tales-of-the-m1-gpu/
- The Register（NVIDIA から盗まれたデータの流出, 2022）: https://www.theregister.com/2022/03/05/nvidia_stolen_certificate/
- LWN「chardet の再ライセンス」: https://lwn.net/Articles/1061534/
- The Register（chardet の書き直し, 2026）: https://www.theregister.com/2026/03/06/ai_kills_software_licensing/
- chardet issue #327「No right to relicense this project」: https://github.com/chardet/chardet/issues/327
- MALUS「Clean Room as a Service」: https://malus.sh/
- Simon Willison による MALUS の紹介: https://simonwillison.net/2026/mar/12/malus

## クレジット
- 音声合成: AivisSpeech
- 解説（タカミ）: 阿井田 茂（CV：古山キリヲ）
- 聞き手（ユウ）: M2（Style-Bert-VITS2 付属モデル / CC BY-SA 4.0）
