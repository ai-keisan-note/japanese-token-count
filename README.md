# 日本語のトークン数の実測データ（24モデル・2026年12月21日測定）

同じ日本語の文章が、AI のモデルごとに何トークンになるかを、各社が公開しているトークナイザーで数えたデータと、数えたプログラムです。

結果の表・料金の計算機・解説は、こちらの記事にまとめています。

**[トークン数は日本語で何文字？24モデルの実測表と、文字数から料金を出す計算機（AI計算ノート）](https://pasc15.org/japanese-token-count/)**

## 結果（日本語1000字あたりのトークン数。少ない順）

| モデル（トークナイザー） | 日本語1000字あたり | 1トークンあたりの字数 | 同じ内容の英語に対する倍率 |
|---|---:|---:|---:|
| LLM-jp-4 | 458.7 | 2.18 | 0.79 |
| MiniMax-M3 | 460.0 | 2.17 | 0.85 |
| Sarashina2.2 | 463.1 | 2.16 | 0.75 |
| North Mini Code 1.0 | 508.8 | 1.97 | 0.94 |
| Qwen3.5・3.6・3.8・Qwen4 | 547.1 | 1.83 | 0.96 |
| Gemma 3・Gemma 4 | 569.3 | 1.76 | 0.98 |
| MiMo-V2.6 | 625.1 | 1.60 | 1.14 |
| LFM2.5 | 626.2 | 1.60 | 1.11 |
| DeepSeek-V3.2 | 640.6 | 1.56 | 1.21 |
| GLM-4.7 | 659.9 | 1.52 | 1.23 |
| Llama 3.1・3.3（Llama 3 系） | 676.4 | 1.48 | 1.26 |
| GPT-5 系・GPT-4.1・GPT-4o・o3・o4-mini（o200k_base）・gpt-oss・Phi-4-mini | 714.3 | 1.40 | 1.29 |
| Ministral 3・Devstral 2・Nemotron 3.5・Nemotron 3 Super | 714.5 | 1.40 | 1.31 |
| Kimi K2.5 | 746.4 | 1.34 | 1.42 |
| GPT-4・GPT-3.5（cl100k_base）・Granite 4.1・OLMo 3 | 958.3 | 1.04 | 1.72 |

- 「日本語1000字あたり」は、6種類の日本語の文章（チャットの依頼文・ビジネスメール・技術文書・説明文・法令・小説）それぞれの値の平均です
- 「英語に対する倍率」は、同じ内容の日本語と英語4組の「日本語のトークン数 ÷ 英語のトークン数」の平均です（1より小さいと、日本語のほうが少ない）
- 語彙が同じで、全文章で数が一致したモデルは1行にまとめています。全24モデルの行は `data/summary.csv` にあります

## ファイル

| ファイル | 中身 |
|---|---|
| `data/japanese-token-count-20261221.csv` | 公開用の CSV（日本語の見出し。記事からダウンロードできるものと同じ） |
| `data/summary.csv` | モデルごとの結果（英語の見出し） |
| `data/raw-counts.csv` | 文章ごとの文字数・トークン数・元の文章に戻せたか |
| `data/corpus-info.json` | 文章ごとの文字数と SHA-256 |
| `data/hf-revisions.txt` | 数えた Hugging Face のリポジトリの版（コミット）とライセンス |
| `corpus/` | 数えた文章（日本語6種類・英語4種類） |
| `tools/measure.py` | 数えるプログラム |
| `tools/models.tsv` | 数えたモデルとファイルの一覧 |
| `tools/fetch_tokenizers.sh` | 測ったときと同じ版のトークナイザーを取ってくる |
| `tools/prepare_corpus.py` | 法令と小説の文章を、元の資料から作り直す |

## 数え方

- 測った日：2026年12月21日
- 道具：tokenizers 0.22.0・tiktoken 0.14.0・sentencepiece 0.2.1（Python 3.10）。ネットの API は使っていません
- トークン数：文章全体を1回で数えた数です。会話のひな形（system・user などの印）や、文の始まりを表す特別なトークン（BOS など）は含めません
- 文字数：改行を除いた文字の数です（スペースは数えます）
- 確かめたこと：すべてのモデル・文章で、トークンを文章に戻すと元の文章と一致しました
- GPT-5 系の語彙は o200k_base としました。tiktoken 0.14.0 が「gpt-5」で始まるモデルを o200k_base に対応付けているためです
- Qwen4 は、公式の `tiktoken.model` と `tokenization_qwen4.py` の分け方の規則で数え、`tokenizer-compat/tokenizer.json` の数と一致することを確かめました。Kimi K2.5 も、公式の `tiktoken.model` と `tokenization_kimi.py` の規則で数えました
- Gemma 3 と Llama 3.1 は、元のリポジトリが利用の同意を求めるため、unsloth がそのモデルを複製して公開しているリポジトリのファイルで数えました（元のリポジトリのファイルとは照らし合わせていません）
- 数えていないもの：Claude と Gemini（トークナイザーが公開されておらず、数えるには各社の API が要る）、PLaMo 3（配布元のプログラムを動かす必要がある）

## 数え直すには

```bash
pip install tokenizers==0.22.0 tiktoken==0.14.0 sentencepiece==0.2.1
bash tools/fetch_tokenizers.sh
# 法令と小説の文章を作り直すとき（corpus/ にすでに入っているので、なくても数えられます）
curl -fsSL -o dl/kenpo.xml "https://laws.e-gov.go.jp/api/1/lawdata/321CONSTITUTION"
curl -fsSL -o dl/752_ruby_2438.zip "https://www.aozora.gr.jp/cards/000148/files/752_ruby_2438.zip"
python tools/prepare_corpus.py
# 数える（結果は data/ に書き出されます）
python tools/measure.py .
```

トークナイザーのファイル（`dl/`）は各社のもので、このリポジトリには入れていません。使うときは、各リポジトリのライセンスに従ってください。

## 文章の出どころ

| 文章 | 文字数 | 出どころ |
|---|---:|---|
| チャットの依頼文・ビジネスメール・技術文書（Python のコード入り）・説明文 | 636・647・1,097・689 | AI計算ノートが書いた文章。英語版は同じ内容を英訳したもの。名前・会社名は架空です |
| 法令 | 4,131 | 日本国憲法の前文〜第40条（e-Gov 法令 API）。著作権法第13条により権利の目的となりません |
| 小説 | 7,499 | 夏目漱石『坊っちゃん』第一章（青空文庫 https://www.aozora.gr.jp/cards/000148/card752.html 。ルビと注記を除いた） |

## 引用のしかた

数字を記事やスライドで使うときは、出典を書いてください。書き方の例です。

> 出典：AI計算ノート「トークン数は日本語で何文字？24モデルの実測表と、文字数から料金を出す計算機」（2026年12月21日測定） https://pasc15.org/japanese-token-count/

## ライセンス

- プログラム（`tools/`）：MIT License（`LICENSE`）
- データ（`data/`）と、自作の文章（`corpus/` の `ja_chat`・`ja_email`・`ja_tech`・`ja_explain` と `en_` の4つ）：[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.ja)（`LICENSE-DATA`）。出典を書けば、改変・商用利用も自由です
- `corpus/ja_law.txt`・`corpus/ja_novel.txt`：著作権の対象外・保護期間の切れた作品です

## 更新

毎月上旬に、新しいモデルを足して数え直す予定です。

---

## English summary

Measured token counts of the same Japanese texts across 24 LLM tokenizers (measured on 2026-12-21, locally, without any API). Japanese 1,000 characters become 458.7 tokens with LLM-jp-4 and 714.3 with o200k_base (GPT-5 family), up to 958.3 with cl100k_base. Data: `data/`, code: `tools/`. Article (Japanese): https://pasc15.org/japanese-token-count/ . Code is MIT; data and our own texts are CC BY 4.0.
