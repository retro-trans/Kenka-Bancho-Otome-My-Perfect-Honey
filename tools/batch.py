"""Show the next scene slice or import a reviewed English file by row ID."""
import argparse
import json
import re
from pathlib import Path
from title import WORK, check
TRANSLATION = WORK / "translation/en/scenario.json"
TOKEN = re.compile(r"\[[^][]+\]")


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("scene")
    cli.add_argument("--input",type=Path)
    cli.add_argument("--write",action="store_true")
    cli.add_argument("--count",type=int,default=80)
    args = cli.parse_args()
    rows = json.loads((WORK/"source/scenario.json").read_text(encoding="utf8"))["rows"]
    current = json.loads(TRANSLATION.read_text(encoding="utf8"))
    existing = {r["id"]:r for r in current}
    scene = [r for r in rows if r["scene"]==args.scene and r["kind"]=="text"]
    check(scene,"Unknown scene")
    start = next((i for i,r in enumerate(scene) if r["id"] not in existing),len(scene))
    batch = scene[start:start+args.count]
    check(batch,"Scene complete")
    print(args.scene, start+1, start+len(batch), "of", len(scene),batch[0]["id"],batch[-1]["id"])
    if not args.input:
        for i,r in enumerate(scene[max(0,start-2):start+len(batch)+2],max(0,start-2)+1):
            print(ascii((i,r["line"],r["speaker"],r["jp"])))
        return
    english = args.input.read_text(encoding="utf8").splitlines()
    additions = []
    for r,line in zip(batch,english,strict=True):
        check(r["id"] not in existing,"Already translated "+r["id"])
        check(line.strip() and not re.search(r"[\x00\r\n]",line),"Invalid entry "+r["id"])
        check(TOKEN.findall(line)==r["tokens"],"Token mismatch "+r["id"])
        additions.append(dict(r,en=line,stage="proofread"))
    print(ascii([(r["id"],r["en"]) for r in additions[:2]+additions[-2:]]))
    if args.write:
        target = TRANSLATION.with_suffix(".tmp")
        target.write_text(json.dumps(current+additions,ensure_ascii=False,indent=2),encoding="utf8")
        target.replace(TRANSLATION)


if __name__=="__main__":
    main()

