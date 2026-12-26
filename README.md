# 月影 TSUKIKAGE ｜ DaVinci Resolve向け歌詞・字幕・映像エフェクト集

日本語のリリックビデオを作るための **全63件**。縦書き・横書きの歌詞に、小ルビや読みを付けられます。歌い出しに合わせた一字ずつの表示や、語ごとの色替えにも対応します。

**[月影をダウンロード（DRFX）](https://github.com/GenesisOmniarch/Tsukikage-DaVinci-Resolve/releases/latest/download/TSUKIKAGE.drfx)**　｜　[全63件の早見表（Markdown）](https://github.com/GenesisOmniarch/Tsukikage-DaVinci-Resolve/releases/latest/download/ASSETS.md)　｜　[使い方](studio/guide.md)　｜　[リリース一覧](https://github.com/GenesisOmniarch/Tsukikage-DaVinci-Resolve/releases)

## 最初の歌詞を表示する

1. 編集中のプロジェクトを保存し、`TSUKIKAGE.drfx` をダブルクリックしてインストールします。Resolve が起動中なら再起動します。
2. エディットページで **エフェクトライブラリ → タイトル → 月影 → 基本・歌詞と読み** を選び、V1 の映像の上にある V2 へ配置します。
3. インスペクタで「背景透過」をオンにして、以下の例を入力します。「小ルビ」をオンにすると「今日」の上に「きょう」が白で表示されます。

| 設定 | 入力例 |
|---|---|
| 原詞 | 今日、君を待った。 |
| 小ルビの指定 | `1:2:きょう` |
| 全文の読み | オフ。二重字幕を使うときにオン |
| 縦組み | 縦書きにするときにオン |

### 文字の色

通常の文字と小ルビは **白（#FFFFFF）**、縁と影は **黒（#000000）**、強調色や装飾のアクセントは **真緑（#00FF00）** です。

| 登録名 | 色が変わる場所 | 変更する項目 |
|---|---|---|
| 基本・歌詞と読み | 読んでいる親字と全文の読み | 強調色・親字の強調 |
| 追い色 | 歌い進めた文字や、指定した語 | 強調色・語の強調 |
| 近接反応 | 反応点に近い文字 | 近接色・反応半径 |

文字をすべて白で表示したいときは「強調色」または「近接色」も白にします。発光や反射、元の映像を使う効果では見え方が変わります。

## 表現から選ぶ

| やりたいこと | 月影の登録名 |
|---|---|
| 歌っている語を指定色で示す | 追い色 |
| 一文字ずつカードのようにめくる | 一字ずつ |
| 線が通るタイミングで歌詞を出す | 縦線連動 |
| 映像を歌詞の濃淡で描く | 文字絵 |
| 曲名と再生バーを重ねる | 音楽プレイヤー |
| 次の場面へ回転しながら切り替える | 回転ズーム |

タイトル、エフェクト、ビデオトランジションは **DRFX単体** で使えます。全63件には、歌詞の時刻取り込みや一括配置などの補助機能も含みます。補助機能は必要なときにコピーを ZIP として展開し、[曲別制作の手順](studio/guide.md#曲別制作)に従って Python または Resolve の Lua コンソールから使います。

**確認環境**　Windows、DaVinci Resolve 無料版 21.2.2.9、1920×1080、24fps。ほかの環境での表示や動作は未確認です。画像素材、フォント、学習済みモデルは同梱していません。

## ソースからビルドする

一般の利用には上の DRFX だけをダウンロードしてください。ソースを編集する場合は、リポジトリのルートから次を実行します。

Windows の 64 ビット版 Python 3.11 以降と、DaVinci Resolve に付属する Lua 5.1 を使用します。標準のインストール先以外では、環境変数 `TSUKIKAGE_LUA` に手元の `lua5.1.dll` を指定してください。

~~~powershell
python -B -X utf8 studio/build.py
python -B -X utf8 studio/verify.py
python -B -X utf8 studio/test_titles.py
~~~

出力先は `work/TSUKIKAGE.drfx` です。コマンドの末尾に別の DRFX のパスを指定することもできます。ビルド時はソースと収録内容を検査し、公開リストにある素材だけを使います。

補助機能のテストは以下の手順です。欠字検査には游明朝を使います。別の書体を使う場合は環境変数 `TSUKIKAGE_FONT` にフォントファイルを指定します。音源分離のテストは外部モデルを使わず、作業ファイルの扱いを確認します。

~~~powershell
python -m pip install -r requirements-test.txt
python -B -X utf8 studio/test_tools.py
~~~

| 場所 | 内容 |
|---|---|
| `studio/base/` | 歌詞の組版と動きの雛形 |
| `studio/kit/` | 補助機能の Python と Lua |
| `demo/` | 歌詞の入力例と検証用の合成音 |
| `work/` | 手元の生成物や検証用メディア。Git の対象外 |

## 公開前の確認

`python -B -X utf8 studio/repository.py --index` で、Git に追加したファイルと公開対象の内容を照合できます。`--export work` を指定すると配布用のソース ZIP を作ります。新しいソースを追加する場合は `studio/repository.py` の公開リストを更新し、`--write-ignore` を実行します。実際の歌詞・マーカー・音源・プロジェクトは公開用のファイルと分けてください。

## ライセンス

[MIT License](LICENSE)　© 2026 TSUKIKAGE contributors

制作ツールは Astra 6.3 です。
