"""Read and rebuild the two taunt tables without changing flags or voice IDs."""
import argparse
from io import BytesIO
import json
from pathlib import Path
import re

from PIL import ImageFont
from title import WORK, check, sha

TABLES = {"tanka", "tankareaction"}
DEST = WORK / "translation/en/battle.json"
COMMENT = re.compile(r"//[^\r\n]*")
STRINGS = re.compile(r'"(?:[^"\\]|\\.)*"')


def parse(name, raw):
    return json.loads(COMMENT.sub("",raw) if name=="tanka" else raw)


def fields(name, data):
    if name=="tanka":
        for g,group in enumerate(data["list"]):
            for p,pattern in enumerate(group):
                for col,options in enumerate(pattern):
                    for slot,item in enumerate(options):
                        yield f"tanka:{g}:{p}:{col}:{slot}",item,0
    else:
        for group,items in data.items():
            for i,item in enumerate(items):
                yield f"reaction:{group}:{i}",item,3


def rows(name, raw):
    for key,item,index in fields(name,parse(name,raw)):
        text = item[index]
        extra = {"score":item[1]} if name=="tanka" else {"voice":item[0]}
        yield dict(id=key,kind="taunt" if name=="tanka" else "reaction",
                   jp=text,source_sha256=sha(text.encode()),**extra)


# Font size and usable bubble width in pixels, measured in the running game.
# Text size in pixels, bubble width and most lines. The game wraps the taunt options itself.
BUBBLES = {"tanka":(23.6,169,2),"tankareaction":(29.2,290,4)}


def fit(text, name, fontdata):
    """Break lines that are too wide for their speech bubble."""
    size,limit,most = BUBBLES[name]
    face = ImageFont.truetype(BytesIO(fontdata),size)
    lines = []
    for line in text.split("\n"):
        if face.getlength(line)>limit:
            words = line.split(" ")
            check(len(words)>1,"Long word "+text)
            line = min((" ".join(words[:i])+"\n"+" ".join(words[i:]) for i in range(1,len(words))),
                       key=lambda pair:max(map(face.getlength,pair.split("\n"))))
            check(max(map(face.getlength,line.split("\n")))<=limit,"Wide line "+text)
        lines.extend(line.split("\n"))
    check(len(lines)<=most,"Too many lines "+text)
    return "\n".join(lines)


def replace(name, raw, entries, fontdata=None):
    data = parse(name,raw)
    replacements = []
    for key,item,index in fields(name,data):
        jp = item[index]
        if key in entries:
            row = entries[key]
            check(row["source_sha256"]==sha(jp.encode()),"Source mismatch "+key)
            value = row["en"]
            check(value.strip() and value.count("\n")==jp.count("\n"),"Invalid line "+key)
            if fontdata:
                wrapped = fit(value,name,fontdata)
                value = wrapped if name!="tanka" else value
                if name=="tanka" and int(key.split(":")[3])<2:
                    # The game joins the chosen options without adding spaces.
                    value += " "
            item[index] = value
        replacements.append((jp,item[index]))
    seq = iter(replacements)

    def insert(match):
        old,new = next(seq)
        check(json.loads(match[1])==old,"Table order changed")
        return match.group().replace(match[1],json.dumps(new),1) if old!=new else match.group()

    pattern = r'\[\s*("(?:[^"\\]|\\.)*")\s*,\s*[012]\s*\]' if name=="tanka" else r'\[\s*(?:"(?:[^"\\]|\\.)*"\s*,\s*){3}("(?:[^"\\]|\\.)*")\s*\]'
    result = re.sub(pattern,insert,raw)
    check(next(seq,None) is None and parse(name,result)==data,"Table readback failed")
    return result


def main():
    from scenario import load
    cli = argparse.ArgumentParser()
    cli.add_argument("--reference",type=Path)
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    env,_ = load()
    sources = {o.peek_name():o.read().m_Script for o in env.objects if o.type.name=="TextAsset" and o.peek_name() in TABLES}
    check(sources.keys()==TABLES,"Missing tables")
    records = [r for name,raw in sorted(sources.items()) for r in rows(name,raw)]
    known = {}
    if args.reference:
        known = {r["id"]:r for r in json.loads(args.reference.read_text(encoding="utf8"))}
    entries = {}
    for r in records:
        prior = known.get(r["id"])
        if prior and prior["source_sha256"]==r["source_sha256"]:
            entries[r["id"]] = dict(r,en=prior["en"],stage="draft")
    for name,raw in sources.items():
        check(replace(name,raw,{})==raw,"Baseline changed "+name)
        replace(name,raw,entries)
    print("Rows",len(records),"exact reference matches",len(entries))
    print(ascii([(r["id"],r["en"]) for r in list(entries.values())[:4]]))
    if args.write:
        (WORK/"source/battle.json").write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding="utf8")
        if entries:
            with DEST.open("x",encoding="utf8") as out:
                json.dump(list(entries.values()),out,ensure_ascii=False,indent=2)


if __name__=="__main__":
    main()
