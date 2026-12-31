"""Export reviewed English fields only. Run on a bilingual working file, never a source dump."""
import argparse
import json
from pathlib import Path
import re

from title import WORK, check

ID = re.compile(r"[A-Za-z0-9_.:/-]+")
JAPANESE = re.compile(r"[\u3000-\u30ff\u3400-\u9fff\uf900-\ufaff\uff61-\uff9f]")


def export(rows):
    out, seen = [], set()
    for row in rows:
        entry = {k: row[k] for k in ("id", "source_sha256", "en", "stage")}
        check(ID.fullmatch(entry["id"]) and entry["id"] not in seen, "Invalid or duplicate ID")
        seen.add(entry["id"])
        check(re.fullmatch("[0-9a-f]{64}", entry["source_sha256"]), "Missing source fingerprint")
        check(entry["stage"] in {"draft", "accuracy", "editorial", "proofread"}, "Bad stage")
        # The protagonist's name is substituted by the script engine.
        visible = entry["en"].replace("[主人公]", "")
        check((visible.strip() or entry["id"].startswith("us:")) and not JAPANESE.search(visible), "Review "+entry["id"])
        out.append(entry)
    check(out, "Empty export")
    return out


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path)
    parser.add_argument("--write", action="store_true")
    args = parser.parse_args()
    src = args.input.resolve()
    check(src.is_relative_to((WORK/"translation/en").resolve()) and src.suffix == ".json"
          and not src.name.endswith(".en.json"), "Select work/translation/en/<name>.json")
    output = src.with_suffix(".en.json")
    rows = export(json.loads(src.read_text(encoding="utf-8")))
    print(output, len(rows), "rows", json.dumps(rows[:2]))
    if args.write:
        output.write_text(json.dumps(rows, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
