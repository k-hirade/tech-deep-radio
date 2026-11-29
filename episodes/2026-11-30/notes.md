# #011 8ビットの掛け算を重ねて、倍精度の答えをぴったり作る（2026-11-30）

AI 向けの GPU では、倍精度（FP64）の回路がどんどん細くなっています。そのかわりに太くなった8ビットや4ビットの小さな演算器を何十回も使って、倍精度の行列のかけ算を組み立てる「尾崎スキーム」が話題です。きっかけは、Hacker News で1位になった ETH チューリッヒのプレプリント「FP64 Is All You Want, INT8 Is All You Need, FP4/6/8 Is All You Have」でした。

まず、浮動小数点の数は桁の位置をそろえればただの整数だということと、整数の掛け算には丸めがないことを確かめます。そこから、筆算のように数を切り分ける尾崎スキームと、孫子算経の「余りのパズル」（中国の剰余定理）を使って回数を減らした尾崎スキーム2へと進みます。精度保証付き数値計算の研究から生まれた、日本の研究者たちの仕事です。

後半は、FP8 や FP4 での工夫と、「83倍」という数字の読み方、行の中で大きさがばらばらなデータに弱いこと、行列のかけ算にしか効かないことなど、限界の話をします。

※ この台本はAI（Claude）の支援で作成しています。
※ ETH の論文は査読前のプレプリントで、著者たちも予備的な版としています。「最大83倍」は、倍精度の性能が大きく削られた B300 での、本物の倍精度の回路との比較です。
※ B200 と B300 の倍精度の性能、Rubin の倍精度の性能は、データシートを引いた二次情報や報道によるもので、台本ではおおよその値で紹介しています。
※ ETH の論文の題名が松岡聡さんの論文への応答のように読める、というのは番組側の感想で、著者たちがそう述べているわけではありません。
※ イメージをつかむため、厳密さを捨てて単純化して説明しています。

## 出典・参考
- Mazumder, Calotoiu, Hoefler「FP64 Is All You Want, INT8 Is All You Need, FP4/6/8 Is All You Have」（arXiv）: https://arxiv.org/abs/2609.37693
- Hacker News の議論: https://news.ycombinator.com/item?id=50685643
- Ozaki, Ogita, Oishi, Rump「Error-free transformations of matrix multiplication by using fast routines of matrix multiplication and its applications」（Numerical Algorithms, 2012）: https://waseda.elsevierpure.com/en/publications/error-free-transformations-of-matrix-multiplication-by-using-fast/
- Ootomo, Ozaki, Yokota「DGEMM on integer matrix multiplication unit」（arXiv）: https://arxiv.org/abs/2306.11975
- Ozaki, Uchino, Imamura による尾崎スキーム2の論文（arXiv）: https://arxiv.org/abs/2504.08009
- GEMMul8（RIKEN R-CCS）: https://github.com/RIKEN-RCCS/GEMMul8
- NVIDIA「Unlocking Tensor Core Performance with Floating Point Emulation in cuBLAS」: https://developer.nvidia.com/blog/unlocking-tensor-core-performance-with-floating-point-emulation-in-cublas/
- NVIDIA「Faster Scientific Simulations with New FP64 Algorithms in NVIDIA cuBLAS」: https://developer.nvidia.com/blog/faster-scientific-simulations-with-new-fp64-algorithms-in-nvidia-cublas/
- Satoshi Matsuoka「FP8 is All You Need (Part 1)」（arXiv）: https://arxiv.org/abs/2606.06510
- Supercomputing News「Do we still need GPUs?」（Dongarra, Hoefler, Matsuoka）: https://www.supercomputing.news/hpc/do-we-still-need-gpus-dongarra-hoefler-matsuoka
- B300 の性能（Glenn K. Lockwood のメモ）: https://glennklockwood.com/garden/processors/B300
- Tom's Hardware「Nvidia shares Blackwell Ultra's secrets」: https://www.tomshardware.com/pc-components/gpus/nvidia-shares-blackwell-ultras-secrets-nvfp4-boost-detailed-and-pcie-6-0-support
- HPCwire「Nvidia Recommits to FP64 with a New GPU: the Rubin HPC」: https://www.hpcwire.com/2026/11/16/nvidia-recommits-to-fp64-with-a-new-gpu-the-rubin-hpc/
- OCP Microscaling Formats（MX）の解説論文: https://arxiv.org/abs/2310.10537
- William Kahan（ACM チューリング賞）: https://amturing.acm.org/award_recipient/kahan_1023746

## クレジット
- 音声合成: AivisSpeech
- 解説（タカミ）: 阿井田 茂（CV：古山キリヲ）
- 聞き手（ユウ）: M2（Style-Bert-VITS2 付属モデル / CC BY-SA 4.0）
