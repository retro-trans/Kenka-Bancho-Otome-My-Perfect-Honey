"""PCSG01042 title metadata round trip. No changes to the package or installed files."""
import argparse
import hashlib
import json
from pathlib import Path
import struct

ROOT = Path(__file__).resolve().parents[1]
WORK = ROOT / "work"
PKG_HASH = "667e84fa2775075790e830cb0d752ae8cf9febb3e85640dfae4c1bcb1c35434a"
SFO_HASH = "2fb3d4ff82667ff724e53cd8698db5e1b4f2fa6b23fbb0356550e423aef70cf7"
SFO_START, SFO_SIZE = 0xc10, 0x530
FIELDS = ("STITLE", "TITLE")
EXPECTED = dict(TITLE_ID="PCSG01042", APP_VER="01.00", VERSION="01.02",
                CONTENT_ID="JP0365-PCSG01042_00-0000000000000000", PSP2_DISP_VER="03.650")


def check(ok, reason):
    if not ok:
        raise ValueError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def source(full=False):
    paths = list((WORK / "output").glob("*.pkg"))
    check(len(paths) == 1, "Expected one original PKG in work/output")
    pkg = paths[0]
    check(pkg.stat().st_size == 1707004384, "Unexpected package size")
    with pkg.open("rb") as f:
        head = f.read(SFO_START + SFO_SIZE)
        check(head[:4] == b"\x7fPKG" and head[48:84] == EXPECTED["CONTENT_ID"].encode(),
              "Wrong package")
        data = head[SFO_START:]
        check(sha(data) == SFO_HASH, "Unexpected SFO fingerprint")
        if full:
            f.seek(0)
            check(hashlib.file_digest(f, "sha256").hexdigest() == PKG_HASH, "PKG hash mismatch")
            print("Verified package SHA256", PKG_HASH)
    return data


def parse(data):
    check(len(data) == SFO_SIZE and data[:4] == b"\x00PSF", "Invalid SFO")
    keys, values, n = struct.unpack_from("<III", data, 8)
    check(20 + 16*n <= keys < values <= len(data), "Invalid SFO index")
    spans, strings = [], {}
    seen = set()
    for i in range(n):
        pos = 20 + 16*i
        k, fmt, used, cap, off = struct.unpack_from("<HHIII", data, pos)
        end = data.find(b"\0", keys+k, values)
        check(end > keys+k, "Invalid key")
        key = data[keys+k:end].decode("ascii")
        check(key not in seen, "Duplicate key")
        seen.add(key)
        p = values + off
        check(used <= cap and p+cap <= len(data), f"Invalid size at {key}")
        check(all(p+cap <= a or p >= b for a,b in spans), "Overlapping values")
        spans.append((p,p+cap))
        if fmt == 0x204:
            raw = data[p:p+used]
            check(raw.endswith(b"\0") and raw.count(0) == 1, f"Bad terminator at {key}")
            strings[key] = (raw[:-1].decode("utf-8"), pos+4, p, cap)
    for key, value in EXPECTED.items():
        check(key in strings and strings[key][0] == value, f"Mismatch at {key}")
    check(set(FIELDS) <= strings.keys(), "Missing title field")
    return strings


def extract(data):
    table = parse(data)
    rows = []
    for key in FIELDS:
        jp, _, start, capacity = table[key]
        rows.append(dict(id="sfo."+key, jp=jp, source_sha256=sha(jp.encode()),
                         offset=start, capacity=capacity, en="", stage="extracted"))
    return rows


def rebuild(data, rows):
    table = parse(data)
    check(len(rows) == len(FIELDS) and {r["id"] for r in rows} == {"sfo."+k for k in FIELDS},
          "Expected both title records exactly once")
    result = bytearray(data)
    for row in rows:
        key = row["id"][4:]
        old, size_field, start, cap = table[key]
        check(row["source_sha256"] == sha(old.encode()), "Stale translation at "+key)
        text = row["en"]
        check(text.strip() and "\0" not in text, "Empty or invalid title")
        value = text.encode("utf-8") + b"\0"
        check(len(value) <= cap, "Overflow at "+key)
        struct.pack_into("<I", result, size_field, len(value))
        result[start:start+cap] = value.ljust(cap, b"\0")
    built = bytes(result)
    decoded = parse(built)
    for row in rows:
        check(decoded[row["id"][4:]][0] == row["en"], "Readback mismatch")
    return built


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--full", action="store_true", help="Also hash the complete original")
    parser.add_argument("--write", action="store_true", help="Save source records and offline QA copy")
    args = parser.parse_args()
    data = source(args.full)
    original = extract(data)
    check(rebuild(data, [dict(r, en=r["jp"]) for r in original]) == data, "Baseline failed")
    print("Baseline byte-identical", sha(data), EXPECTED)
    trans = WORK / "translation/en/title.en.json"
    rows = json.loads(trans.read_text(encoding="utf-8")) if trans.exists() else [dict(r, en="Kenka Bancho Otome: My Perfect Honey", stage="proofread") for r in original] 
    built = rebuild(data, rows)
    for key in FIELDS:
        text, _, pos, cap = parse(built)[key]
        print(f"sfo.{key} at {pos:#x} -> {text!r} ({len(text.encode())+1}/{cap} bytes with NUL)")
    print("QA SFO", sha(built))
    if args.write:
        folder = WORK / "source"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "title.json").write_text(json.dumps(original, ensure_ascii=False, indent=2)+"\n",
                                            encoding="utf-8")
        translations = {r["id"]: r for r in rows}
        working = trans.with_name("title.json")
        if not working.exists():
            bilingual = [dict(r, en=translations[r["id"]]["en"], stage=translations[r["id"]]["stage"])
                         for r in original]
            working.write_text(json.dumps(bilingual, ensure_ascii=False, indent=2)+"\n", encoding="utf-8")
        qa = WORK / "qa/0.1.49"
        qa.mkdir(parents=True, exist_ok=True)
        target = qa / "title-preview.sfo"
        target.write_bytes(built)
        check(target.read_bytes() == built, "Disk verification failed")
    else:
        print("Dry run. Use --write to export the records and standalone QA SFO.")


if __name__ == "__main__":
    main()




















































