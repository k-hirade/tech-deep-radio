# #023 遠隔手術がどこまで遠くからできるかは、光の速さが決めている（2026-12-12）

この夏、青森県で、三十キロ離れた病院から手術ロボットを動かしてがんを取る臨床研究が始まりました。ロボット手術の外科医は、もともと患者さんから離れた操作席に座っていて、手の動きは電気の信号になって道具に届いています。それなら線を延ばせばどこからでも手術できそうですが、そう簡単にはいきません。

鍵になるのは「遅れ」です。二〇〇一年に大西洋をまたいで行われた「リンドバーグ作戦」を入り口に、ほんの〇・三秒の遅れがなぜ手術を危うくするのかを考えます。地球の裏側からでは光の速さそのものが壁になる一方で、近い距離では、遅れの大半が回線ではなく映像を詰めたりほどいたりする時間だったという、意外な話も出てきます。

後半は、回線が切れたときに備える仕組みと、遠くの名医が地元の外科医に手を添えるという今の現実的な形、手ごたえが伝わらない問題や、まだ確かめている途中だという限界も考えます。

※ この台本はAI（Claude）の支援で作成しています。
※ 遅れの目安（0.2秒を超えると操作しにくくなり、0.3秒を超えると失敗が増え、0.7秒を超えるとほぼ作業にならない）は、日本の論文（Surgery Today, 2021）がほかの研究から引用している目安で、研究によって数字は異なります。
※ リンドバーグ作戦の数字（遅れの平均0.155秒、豚での練習から決めた0.33秒の線、患者さんの年齢、手術時間）は、二次資料をもとにしています。資料によって距離や手術時間の書き方に違いがあります。Nature の論文本文は確認できていません。
※ 光ファイバーの中の光が千分の一秒で約200km進むという数字や、日本とブラジルの往復で0.2秒近くかかるという話は、番組でのざっくりした試算です。
※ 映像を小さく詰めるときに「前のコマとの違いだけを送る」ために待ち時間が生じる、という説明は、仕組みを単純化した一般向けの説明です。実際の遅れの内訳は機器や設定によって違います。
※ 青森の臨床研究の内容（約30km、患者5人、地元の外科医が操作し弘前大学の指導医が遠隔で支援する形、2年程度での実用化の目標）は、2026年10月の報道によるものです。対象のがんについては「消化器がん」「大腸がん」と書き方に違いがあります。
※ 日本外科学会の遠隔手術ガイドライン（2022年）の具体的な中身は、本文を確認できていません。
※ da Vinci 5 で組織にかかる力が最大で約4割減ったという数字は、メーカーが発表した臨床前の試験の結果です。
※ 中国の比較試験（72人）は、遠隔手術が「劣っているとは言えない」ことを示したもので、同じくらい安全だと言い切れる段階ではありません。

## 出典・参考
- 熊本日日新聞（共同通信）「ロボット遠隔手術、初の臨床応用 弘前大」: https://kumanichi.com/articles/2046478
- Social implementation of a remote surgery system in Japan（Surgery Today, 2021）: https://pmc.ncbi.nlm.nih.gov/articles/PMC8948127/
- MONOist「110km離れた遠隔手術実証を開始」: https://monoist.itmedia.co.jp/mn/spv/2610/01/news071.html
- NTTドコモ「5G Evo.&6G で実現する遠隔ロボット手術」: https://www.docomo.ne.jp/corporate/technology/rd/6g/006/
- ケアネット「泌尿器科ロボット支援手術、遠隔手術が現地手術に非劣性/BMJ」: https://www.carenet.com/news/journal/carenet/62265
- Transatlantic robot-assisted telesurgery（Nature, 2001）: https://pubmed.ncbi.nlm.nih.gov/11574874/
- Scientific American「First Complete Trans-Atlantic Robotic Surgery」: https://www.scientificamerican.com/article/first-complete-trans-atla/
- The Japan Times「First-ever surgery employing remote robots is performed」: https://www.japantimes.co.jp/news/2001/09/21/national/first-ever-surgery-employing-remote-robots-is-performed
- Wikipedia「Lindbergh operation」: https://en.wikipedia.org/wiki/Lindbergh_operation
- Wikipedia「Robotic surgery」: https://en.wikipedia.org/wiki/Robotic_surgery
- Wikipedia「Remote surgery」: https://en.wikipedia.org/wiki/Remote_surgery
- Intuitive「da Vinci 5 の FDA 承認」: https://investor.intuitivesurgical.com/news-releases/news-release-details/intuitive-announces-fda-clearance-fifth-generation-robotic
- EE Times Japan「hinotori」: https://eetimes.itmedia.co.jp/ee/articles/2301/19/news047_2.html

## クレジット
- 音声合成: AivisSpeech
- 解説（タカミ）: 阿井田 茂（CV：古山キリヲ）
- 聞き手（ユウ）: M2（Style-Bert-VITS2 付属モデル / CC BY-SA 4.0）
