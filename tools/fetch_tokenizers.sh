#!/usr/bin/env bash
# 測定に使ったトークナイザーのファイルを、測ったときと同じ版（コミット）で dl/ に取ってくる。
# 使い方：リポジトリの一番上で  bash tools/fetch_tokenizers.sh
# トークナイザーのファイルは各社のもので、このリポジトリには入れていない（ライセンスは各リポジトリを参照）。
set -eu
cd "$(dirname "$0")/.."
mkdir -p dl/tok dl/tkcache

hf() {  # hf <保存先の名前> <リポジトリ> <コミット> <取るファイル> [<保存するファイル名>]
  local key=$1 repo=$2 rev=$3 src=$4 dst=${5:-$(basename "$4")}
  mkdir -p "dl/tok/$key"
  curl -fsSL -o "dl/tok/$key/$dst" "https://huggingface.co/$repo/resolve/$rev/$src"
  echo "ok  $key/$dst"
}

hf gpt-oss         openai/gpt-oss-20b                                  6cee5e81ee83917806bbde320786a8fb61efebee tokenizer.json
hf gemma4          google/gemma-4-31B-it                               842da3794eaa0b77d5f08bae87a17459d91ff475 tokenizer.json
hf gemma3          unsloth/gemma-3-27b-it                              7a5a3053dbd5d1d58e48159e87b9df2fc545a49a tokenizer.json
hf qwen3.5         Qwen/Qwen3.5-9B                                     c202236235762e1c871ad0ccb60c8ee5ba337b9a tokenizer.json
hf qwen3.6         Qwen/Qwen3.6-35B-A3B                                345d467b117d1fd5eda9b879a5988de9ae5f47a7 tokenizer.json
hf qwen3.8         Qwen/Qwen3.8-27B                                    37561816e66b5b9153b1b64c10968c18c1e6f4a0 tokenizer.json
hf qwen4           Qwen/Qwen4-35B-A3B                                  c93e56b88723044caa5fb44d752795e41f7a0cc8 tiktoken.model
hf qwen4           Qwen/Qwen4-35B-A3B                                  c93e56b88723044caa5fb44d752795e41f7a0cc8 tokenizer-compat/tokenizer.json tokenizer.json
hf llama3.1        unsloth/Llama-3.1-8B-Instruct                       4699cc75b550f9c6f3173fb80f4703b62d946aa5 tokenizer.json
hf ministral3      mistralai/Ministral-3-14B-Instruct-2512             d5c22c88d8d86ab6a1eb7a0a804720a111810dee tokenizer.json
hf deepseek-v3.2   deepseek-ai/DeepSeek-V3.2                           a7e62ac04ecb2c0a54d736dc46601c5606cf10a6 tokenizer.json
hf glm-4.7         zai-org/GLM-4.7-Flash                               7dd20894a642a0aa287e9827cb1a1f7f91386b67 tokenizer.json
hf kimi-k2.5       moonshotai/Kimi-K2.5                                94b44e57fb4797fde1c1872bed70aef3c93a07f6 tiktoken.model
hf minimax-m3      MiniMaxAI/MiniMax-M3                                8f11016727d9e05be3ca12d45ce8ad88ccb2bafe tokenizer.json
hf mimo-v2.6       XiaomiMiMo/MiMo-V2.6-Flash-RL                       9ab15d2b55a7c40b0886b26ca22ef3b52f1d9f92 tokenizer.json
hf nemotron-3.5    nvidia/NVIDIA-Nemotron-3.5-Lightning-30B-A3B-BF16   a9904d24bcc1d289a1950fa9d2b978c47cf903b9 tokenizer.json
hf granite-4.1     ibm-granite/granite-4.1-3b                          c0650403e44e78ec0262dab1c90914c65b196c4e tokenizer.json
hf lfm2.5          LiquidAI/LFM2.5-1.2B-Instruct                       b9d816ab510f9a28dca37cb182e9da8b0226e13c tokenizer.json
hf olmo-3          allenai/Olmo-3-7B-Instruct                          6e5971d9eba42665f5bd5a0fcf047f299ce1dccc tokenizer.json
hf phi-4-mini      microsoft/Phi-4-mini-instruct                       cfbefacb99257ffa30c83adab238a50856ac3083 tokenizer.json
hf north-mini-code CohereLabs/North-Mini-Code-1.0                      d11e61a842617a22dc328552fa5bb86231ee4f37 tokenizer.json
hf llm-jp-4        llm-jp/llm-jp-4-8b-instruct                         098f2b2cf33021eba19a6d3582aa3d071ccc0aff tokenizer.json
hf sarashina2.2    sbintuitions/sarashina2.2-3b-instruct-v0.1          4f3626fb1b64b3e97c908e67f27b2d627ba2a999 tokenizer.model

# OpenAI の語彙（tiktoken が使うファイル）
for e in o200k_base cl100k_base; do
  curl -fsSL -o "dl/tkcache/$e.tiktoken" "https://openaipublic.blob.core.windows.net/encodings/$e.tiktoken"
  echo "ok  tkcache/$e.tiktoken"
done
# tiktoken はネットから取りに行こうとするので、同じファイルを tiktoken のキャッシュの名前でも置く
python - <<'PY'
import hashlib, shutil
for e in ["o200k_base", "cl100k_base"]:
    url = f"https://openaipublic.blob.core.windows.net/encodings/{e}.tiktoken"
    shutil.copy(f"dl/tkcache/{e}.tiktoken", "dl/tkcache/" + hashlib.sha1(url.encode()).hexdigest())
PY
echo "done"
