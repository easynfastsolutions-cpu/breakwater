import json
from pathlib import Path

root = Path(__file__).resolve().parent
def read(name):
    return (root / name).read_text(encoding="utf-8-sig")
def embed(name):
    return json.dumps(json.loads(read(name)),separators=(",",":")).replace("<",r"\u003c")
html = read("template.html")
for marker, value in [("/*PARSER*/",read("pools.js")),("/*SCANNER*/",read("scanner.js")),
                      ("/*ACTIVITY*/",read("activity.js")),
                      ("/*DAILY*/",embed("daily.json") if (root/'daily.json').exists() else "null"),
                      ("/*DATA*/",embed("snapshot.json")),("/*FOLLOW*/",embed("followup.json"))]:
    assert html.count(marker)==1
    html = html.replace(marker,value)
(root / "index.html").write_text(html,encoding="utf8",newline="\n")
