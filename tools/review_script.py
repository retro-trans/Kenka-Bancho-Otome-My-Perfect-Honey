"""Check dialogue boundaries, normalize speech punctuation and report review gaps."""
import argparse
import json
from collections import Counter
from title import WORK, check

WORKING = WORK / "translation/en/scenario.json"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    rows = json.loads(WORKING.read_text(encoding="utf8"))
    quoted_scenes = {r["scene"] for r in rows if r["kind"]=="text" and r["jp"].startswith("「")
                     and r["en"].startswith('"') and r["jp"].endswith("」") and r["en"].endswith('"')}
    changed = {}
    warnings = []
    for row in rows:
        if row["kind"]!="text":
            continue
        jp = row["jp"].strip()
        en = row["en"]
        if jp.startswith("（") != en.startswith("(") or jp.endswith("）") != en.endswith(")"):
            warnings.append(row["id"])
        if row["scene"] not in quoted_scenes or row["scene"]=="kboTEXT_04mira_02":
            continue
        revised = en
        if jp.startswith("「") and revised.startswith('"'):
            revised = revised[1:]
        if jp.endswith("」") and revised.endswith('"') and (en.startswith('"') or en.count('"')%2==1):
            revised = revised[:-1]
        if revised!=en:
            check(revised.strip(),"Empty dialogue "+row["id"])
            changed[row["id"]] = [en,revised]
            row["en"] = revised
    print("Unmatched thoughts",warnings)
    print("Scenes",sorted(quoted_scenes))
    print("Outer speech marks",len(changed),ascii(list(changed.items())[:4]))
    print("Dialogue by stage",Counter(r["stage"] for r in rows if r["kind"]=="text"))
    if args.write:
        check(not warnings,"Review thought boundaries")
        (WORK/"qa"/"speech-marks.json").write_text(json.dumps(changed,indent=2,ensure_ascii=False),encoding="utf8")
        tmp = WORKING.with_suffix(".tmp")
        tmp.write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding="utf8")
        tmp.replace(WORKING)


if __name__=="__main__":
    main()
