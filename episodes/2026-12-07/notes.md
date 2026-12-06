# #018 「かざす」を「タッチ」に変えたら、Suicaの改札は間に合った（2026-12-07）

毎朝なにげなくやっている、改札での「ピッ」。急いでいる人のカードが改札の上にいるのは0.2秒ほどしかなく、改札機がカードとやりとりできる時間は0.1秒しかありません。そのあいだに、電池のないカードを起こして、本物かどうか確かめて、運賃を引いて書き込むところまで終わらせています。

今回は、1967年に大阪の北千里駅で動き出した世界初の自動改札から話を始めます。IH コンロと同じ仕組みで電気をもらうカード、百を超える引き出しをまとめて開ける工夫、書き込みの返事が届かなかったときに「あとでつじつまを合わせる」考え方、そして1990年代の実験で、案内を「かざす」から「タッチ」に変えただけで読み取りの失敗が大きく減った話をします。

最後は、JR東日本が9月に発表した、Suica のエリアを2026年度末にひとつにまとめる計画につなげます。二十五年前には改札機の中で全部やるしかなかった仕事を、いまは遠くのコンピューターに任せられるようになった理由を探ります。

※ この台本はAI（Claude）の支援で作成しています。
※ 0.1秒・0.2秒・平均0.52秒、実験の結果、運賃計算や「仮の記録」の仕組み、記録をためておける期間などの数字は、2005年に発表された椎橋章夫さんの論文によるもので、Suica が始まったころの仕組みです。いまの改札機の細かい仕様は公表されていません。
※ 読み取り面が手前に傾いているのがカードを当てやすくするためだという点は、一般に言われている説明で、公式の資料では確認できていません。
※ 読み取り範囲（Suica の改札で約8.5センチ、クレジットカードのタッチで約4センチ）や、通信の速さに大きな差はないという見方は、記者の鈴木淳也さんの取材記事によるものです。
※ センターサーバー方式で往復の時間が増えても全体の時間はほとんど変わらないという点は、JR東日本の説明によるもので、具体的な時間は公表されていません。
※ 「どこでも改札（仮称）」を2030年度から導入するという点は報道によるもので、内容や時期は今後変わる可能性があります。タッチせずに歩いて通れる改札は構想の段階で、使う技術は公表されていません。
※ 白川功さんが路線図を点と線のつながりとして扱う数学で定期券の判定に取り組んだという経緯は、講談社ブルーバックスの記事などによるものです。
※ 香港の Octopus が FeliCa の最初の採用例だという点はソニーの説明によるもので、「世界初の非接触ICカード乗車券」かどうかについては見方が分かれています。
※ イメージをつかむため、厳密さを捨てて単純化して説明しています。

## 出典・参考
- 椎橋章夫「ICカード乗車券システムにおける自律分散高速処理技術とそのアプリケーション」計測自動制御学会産業論文集 Vol.4 No.7 (2005): https://www.sice.jp/ia-j/papers/jitk6-20050722-1305.pdf
- JR東日本 プレスリリース（2026年9月8日、Suica 利用エリアの統合）: https://www.jreast.co.jp/press/2026/20260908_ho03.pdf
- JR東日本 プレスリリース（2023年4月4日、新しいSuica改札システム）: https://www.jreast.co.jp/press/2023/20230404_ho02.pdf
- JR東日本 プレスリリース（2024年12月10日、Suica Renaissance）: https://www.jreast.co.jp/press/2024/20241210_ho03.pdf
- Impress Watch 鈴木淳也「Pay Attention」（Suica とタッチ決済の処理時間・読み取り範囲）: https://www.watch.impress.co.jp/docs/series/suzukij/1316685.html
- Impress Watch 鈴木淳也「Pay Attention」（センターサーバー方式）: https://www.watch.impress.co.jp/docs/series/suzukij/1491772.html
- Impress Watch 鈴木淳也「Pay Attention」（センターサーバー方式についての JR東日本への質問）: https://www.watch.impress.co.jp/docs/series/suzukij/1493515.html
- Impress Watch（センターサーバー方式の導入開始）: https://www.watch.impress.co.jp/docs/news/1490956.html
- ITmedia NEWS「何が変わる? 『次期Suica』大刷新の中身」: https://www.itmedia.co.jp/news/article/2412/17/1241217170/2
- ブルーバックス編集部「世界初の自動改札システムが日本に登場（1967年）」: https://gendai.media/articles/-/70696
- IEEE Japan Council「鉄道用自動改札システム」IEEE Milestone 受賞: https://www.ieee-jp.org/japancouncil/jchc/adm/jidokaisatsu.pdf
- Sony「FeliCa Contactless IC Card System」: https://sony.co.jp/en/Products/felica/about/scheme.html
- Sony「What is Octopus Card?」: https://www.sony.co.jp/en/Products/felica/casestudy/article/octopus.html

## クレジット
- 音声合成: AivisSpeech
- 解説（タカミ）: 阿井田 茂（CV：古山キリヲ）
- 聞き手（ユウ）: M2（Style-Bert-VITS2 付属モデル / CC BY-SA 4.0）
