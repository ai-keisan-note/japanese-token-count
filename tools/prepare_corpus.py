# 法令（日本国憲法 前文〜第40条）と小説（坊っちゃん 第一章）の文章を、元の資料から作り直す。
# 自作の8つの文章（ja_/en_ の chat・email・tech・explain）は corpus/ にそのまま入っている。
#
# 使い方（リポジトリの一番上で）:
#   curl -fsSL -o dl/kenpo.xml "https://laws.e-gov.go.jp/api/1/lawdata/321CONSTITUTION"
#   curl -fsSL -o dl/752_ruby_2438.zip "https://www.aozora.gr.jp/cards/000148/files/752_ruby_2438.zip"
#   python tools/prepare_corpus.py
import glob, re, sys, zipfile
import xml.etree.ElementTree as ET
from pathlib import Path

B = Path(sys.argv[1]) if len(sys.argv) > 1 else Path(".")

# 小説：青空文庫『坊っちゃん』。ルビ《》・ルビの区切り｜・入力者の注記［＃…］を除き、第一章だけを使う
with zipfile.ZipFile(B / "dl/752_ruby_2438.zip") as z:
    name = [n for n in z.namelist() if n.endswith(".txt")][0]
    t = z.read(name).decode("cp932").replace("\r\n", "\n")
body = t.split("-------------------------------------------------------")[2]
body = body.split("底本：")[0]
body = re.sub(r"《[^》]*》", "", body).replace("｜", "")
body = re.sub(r"［＃[^］]*］", "", body)
ch1 = body.split("\n二\n")[0] if "\n二\n" in body else body
ch1 = ch1.strip().lstrip("一").strip()
lines = [l.strip("\u3000 ") for l in ch1.splitlines() if l.strip()]
(B / "corpus/ja_novel.txt").write_text("\n".join(lines) + "\n", encoding="utf-8")

# 法令：e-Gov 法令 API の日本国憲法。前文と第1条〜第40条
law = ET.parse(B / "dl/kenpo.xml").getroot().find(".//LawBody")
out = ["".join(s.itertext()) for s in law.find("Preamble").iter("Sentence")]
for art in law.iter("Article"):
    if int(art.get("Num").split("_")[0]) > 40:
        break
    cap = art.find("ArticleTitle").text
    out.append(cap + "\u3000" + "".join("".join(p.itertext()).strip() for p in art.iter("Sentence")))
(B / "corpus/ja_law.txt").write_text("\n".join(out) + "\n", encoding="utf-8")
print("ok")
