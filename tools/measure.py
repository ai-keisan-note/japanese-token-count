# 日本語と英語の文章を、各モデルのトークナイザーで数える。
# 使い方: py -3.10 -I -X utf8 tools/measure.py <作業フォルダ>
import csv, hashlib, json, os, sys, statistics
os.environ["TIKTOKEN_CACHE_DIR"] = str(__import__("pathlib").Path(sys.argv[1]) / "dl" / "tkcache")
from pathlib import Path

import tiktoken
from tiktoken.load import load_tiktoken_bpe
from tiktoken_ext import openai_public
from tokenizers import Tokenizer
import sentencepiece as spm

B = Path(sys.argv[1])
CORPUS = B / "corpus"
GENRES_PAIR = ["chat", "email", "tech", "explain"]  # 日英の両方がある文章
GENRES_JA_ONLY = ["law", "novel"]
GENRE_JA = {"chat": "チャットの依頼文", "email": "ビジネスメール", "tech": "技術文書（コード入り）",
            "explain": "説明文", "law": "法令（日本国憲法 前文〜第40条）", "novel": "小説（坊っちゃん 第一章）"}

KIMI_PAT = "|".join([
    r"""[\p{Han}]+""",
    r"""[^\r\n\p{L}\p{N}]?[\p{Lu}\p{Lt}\p{Lm}\p{Lo}\p{M}&&[^\p{Han}]]*[\p{Ll}\p{Lm}\p{Lo}\p{M}&&[^\p{Han}]]+(?i:'s|'t|'re|'ve|'m|'ll|'d)?""",
    r"""[^\r\n\p{L}\p{N}]?[\p{Lu}\p{Lt}\p{Lm}\p{Lo}\p{M}&&[^\p{Han}]]+[\p{Ll}\p{Lm}\p{Lo}\p{M}&&[^\p{Han}]]*(?i:'s|'t|'re|'ve|'m|'ll|'d)?""",
    r"""\p{N}{1,3}""",
    r""" ?[^\s\p{L}\p{N}]+[\r\n]*""",
    r"""\s*[\r\n]+""",
    r"""\s+(?!\S)""",
    r"""\s+""",
])
QWEN4_PAT = (
    r"(?i:'s|'t|'re|'ve|'m|'ll|'d)"
    r"|[^\r\n\p{L}\p{N}]?[\p{L}\p{M}]+"
    r"|\p{N}"
    r"| ?[^\s\p{L}\p{M}\p{N}]+[\r\n]*"
    r"|\s*[\r\n]+"
    r"|\s+(?!\S)"
    r"|\s+"
)


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()


def make_counter(kind, path):
    """文章を受け取り、(トークン数, 元に戻せたか) を返す関数を作る"""
    p = B / path
    if kind == "tiktoken":
        name = p.stem
        ctor = openai_public.ENCODING_CONSTRUCTORS[name]()
        enc = tiktoken.Encoding(name=name, pat_str=ctor["pat_str"],
                                mergeable_ranks=load_tiktoken_bpe(str(p)),
                                special_tokens=ctor["special_tokens"])
        return lambda t: (len(ids := enc.encode_ordinary(t)), enc.decode(ids) == t), len(enc._mergeable_ranks)
    if kind in ("kimi", "qwen4"):
        enc = tiktoken.Encoding(name=kind, pat_str=KIMI_PAT if kind == "kimi" else QWEN4_PAT,
                                mergeable_ranks=load_tiktoken_bpe(str(p)), special_tokens={})
        return lambda t: (len(ids := enc.encode_ordinary(t)), enc.decode(ids) == t), enc.n_vocab
    if kind == "hf":
        tok = Tokenizer.from_file(str(p))
        def f(t):
            ids = tok.encode(t, add_special_tokens=False).ids
            return len(ids), tok.decode(ids, skip_special_tokens=False) == t
        return f, tok.get_vocab_size(with_added_tokens=False)
    if kind == "spm":
        sp = spm.SentencePieceProcessor(model_file=str(p))
        def f(t):
            ids = sp.encode(t)
            return len(ids), sp.decode(ids) == t
        return f, sp.get_piece_size()
    raise ValueError(kind)


def chars(t):
    # 文字数は改行を除いた文字の数（スペースは数える）
    return len(t.replace("\r", "").replace("\n", ""))


def main():
    texts = {}
    for g in GENRES_PAIR:
        texts[("ja", g)] = (CORPUS / f"ja_{g}.txt").read_text(encoding="utf-8")
        texts[("en", g)] = (CORPUS / f"en_{g}.txt").read_text(encoding="utf-8")
    for g in GENRES_JA_ONLY:
        texts[("ja", g)] = (CORPUS / f"ja_{g}.txt").read_text(encoding="utf-8")

    models = list(csv.DictReader(open(B / "tools/models.tsv", encoding="utf-8"), delimiter="\t"))
    raw, summary = [], []
    for m in models:
        count, vocab = make_counter(m["kind"], m["file"])
        per = {}
        for (lang, g), t in texts.items():
            n, ok = count(t)
            raw.append({"key": m["key"], "lang": lang, "genre": g, "chars": chars(t),
                        "words": len(t.split()) if lang == "en" else "", "tokens": n, "roundtrip": ok})
            per[(lang, g)] = (n, chars(t), ok)
        ja_rates = {g: per[("ja", g)][0] / per[("ja", g)][1] * 1000 for g in GENRES_PAIR + GENRES_JA_ONLY}
        ratio = [per[("ja", g)][0] / per[("en", g)][0] for g in GENRES_PAIR]
        en_rate = [per[("en", g)][0] / per[("en", g)][1] * 1000 for g in GENRES_PAIR]
        summary.append({
            "key": m["key"], "label": m["label"], "developer": m["developer"], "repo": m["repo"],
            "vocab": vocab,
            "ja_tokens_per_1000chars": round(statistics.mean(ja_rates.values()), 1),
            **{f"ja_{g}": round(v, 1) for g, v in ja_rates.items()},
            "chars_per_token": round(1000 / statistics.mean(ja_rates.values()), 2),
            "ja_en_ratio": round(statistics.mean(ratio), 2),
            "en_tokens_per_1000chars": round(statistics.mean(en_rate), 1),
            "roundtrip_all": all(v[2] for v in per.values()),
            "file_sha256": sha256(B / m["file"]),
            "note": m["note"],
        })
        print(m["key"], summary[-1]["ja_tokens_per_1000chars"], summary[-1]["ja_en_ratio"], summary[-1]["roundtrip_all"])

    # Qwen4 の確認：tokenizer-compat/tokenizer.json と一致するか
    compat = Tokenizer.from_file(str(B / "dl/tok/qwen4/tokenizer.json"))
    q4, _ = make_counter("qwen4", "dl/tok/qwen4/tiktoken.model")
    print("qwen4 compat一致:", all(len(compat.encode(t, add_special_tokens=False).ids) == q4(t)[0] for t in texts.values()))

    (B / "data").mkdir(exist_ok=True)
    with open(B / "data/raw-counts.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(raw[0].keys())); w.writeheader(); w.writerows(raw)
    summary.sort(key=lambda r: r["ja_tokens_per_1000chars"])
    with open(B / "data/summary.csv", "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(summary[0].keys())); w.writeheader(); w.writerows(summary)
    json.dump({"texts": {f"{l}_{g}": {"chars": chars(t), "sha256": hashlib.sha256(t.encode()).hexdigest()} for (l, g), t in texts.items()},
               "genres": GENRE_JA}, open(B / "data/corpus-info.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)


if __name__ == "__main__":
    main()
