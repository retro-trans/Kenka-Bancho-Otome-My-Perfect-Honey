"""PCSG01042 managed UI literal inventory. Retain all method and string tokens."""
import argparse
import json
from pathlib import Path
import re
import struct
from title import WORK, check, sha
from unity_assets import APP

ASSET = Path("Media/Managed/Assembly-CSharp.dll")
SOURCE = "9960351e0efe6f1aa716de0ca0ee3b69bd94315705f9041a91727afa83ce5720"
JAPANESE = re.compile(r"[\u3040-\u30ff\u3400-\u9fff\uff01-\uff9f]")


def user_strings(blob):
    base = blob.index(b"BSJB")
    version = struct.unpack_from("<I",blob,base+12)[0]
    pos = base+16+version
    count = struct.unpack_from("<H",blob,pos+2)[0]
    pos += 4
    streams = {}
    for _ in range(count):
        start,size = struct.unpack_from("<II",blob,pos)
        end = blob.index(0,pos+8)
        streams[blob[pos+8:end]] = (base+start,size)
        pos = (end+4)&~3
    start,size = streams[b"#US"]
    check(blob[start]==0 and start+size<=len(blob),"Wrong #US bounds")
    pos = start+1
    while pos<start+size:
        key = pos-start
        first = blob[pos]
        if first==0:
            pos+=1
            continue
        width = 1 if first<128 else 2 if first<192 else 4
        length = int.from_bytes(blob[pos:pos+width],"big") & ((1<<(width*8-width))-1)
        pos+=width
        check(length%2==1 and pos+length<=start+size,"Invalid literal")
        value = blob[pos:pos+length-1].decode("utf-16le")
        yield key,pos,value
        pos+=length


def inventory(blob):
    rows = []
    for key,pos,text in user_strings(blob):
        if JAPANESE.search(text):
            rows.append(dict(id=f"us:{key:06x}",offset=pos,capacity=len(text.encode("utf-16le"))//2,
                             jp=text,source_sha256=sha(text.encode())))
    return rows


PROMPTS = {
    # Family name on speaker labels. The label then matches the default, which shows Hinako alone.
    0x115:"",
    # Kana keyboard keys for the letter, number and symbol pages
    0x44a7:"A",0x44d3:"1",0x44f7:"&",
    0x45a5:"<color=#000000>",
    # Developer log and unused route names. The code patch prints them in the save list.
    0x518b:"Hinako",0x51a9:"Morning",0x51b9:"Evening",0x51c9:"Nakayama ",
    0x17c9:"Opt",0x2b47:"Jump",
    0x2acb:"Quick save?",0x2ae5:"Quick load?\nUnsaved data lost!",
    0x2b25:"Skip to choice?",0x2c61:"Back to title?\nSave first to continue later.",
    0x2ccb:"Back to title?",0x2d05:"Back to gallery?",
    0x2d2b:"Back to replay?",0x36c3:"Rewind to selected scene?",
    0x3723:"Play this CG scene?",0x3859:"Reset all?",0x3871:"Apply changes?",
    0x3897:"Discard unsaved settings?",
    0x43d3:"Trophy check...",0x460b:"Use ",0x4615:"?",
    0x4a2d:"Start this story?",0x4ccd:"Replay bonus\nToto & Konparu",
    0x4d2b:"Replay bonus\nKira & Mirako",
    0x4d89:"Replay bonus\nHouoh & Saka",
    0x4de5:"Replay bonus\nHikaru & Saka",
    0x4e21:"Gallery CG unlocked!",
    0x52cd:"Saving data...",0x52ef:"System save error",
    0x5315:"Loading data...",0x5339:"System load error",
    0x5109:"KBO: Perfect Honey",0x53bb:"Noon",0x53f3:"Night",
    0x542b:"Kira",0x5463:"Mirako",0x549b:"Houoh",0x54a7:"UFN",
    0x54b9:"/",0x54bd:" "
}


def relocate(blob, entries):
    original = {k:(p,t) for k,p,t in user_strings(blob)}
    out = bytearray(blob)
    expected = {}
    for row in entries:
        key = int(row["id"][3:],16)
        check(key in PROMPTS and key not in expected,"Unknown or duplicate UI ID")
        pos,source = original[key]
        check(sha(source.encode())==row["source_sha256"],"Stale UI literal")
        text = row["en"]
        payload = text.encode("utf-16le")
        capacity = len(source.encode("utf-16le"))
        check(len(payload)<=capacity<127,"Literal overflow "+row["id"])
        check(blob[pos-1]==capacity+1,"Unexpected length prefix")
        out[pos-1:pos+capacity+1] = (bytes([len(payload)+1])+payload+
            bytes([int(any(c in "\x27-" for c in text))])).ljust(capacity+2,b"\0")
        expected[key] = text
    restored = {k:t for k,p,t in user_strings(bytes(out))}
    check(restored=={k:expected.get(k,t) for k,(p,t) in original.items()},"UI readback failed")
    print(len(entries),"UI literals",sha(out))

    return bytes(out)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--write",action="store_true")
    cli.add_argument("--seed",action="store_true")
    args = cli.parse_args()
    blob = (APP/ASSET).read_bytes()
    check(sha(blob)==SOURCE,"Wrong managed assembly")
    rows = inventory(blob)
    print(len(rows),"Japanese literals")
    known = {r["id"] for r in rows}
    extra = [dict(id=f"us:{key:06x}",offset=pos,capacity=len(text),jp=text,source_sha256=sha(text.encode()))
             for key,pos,text in user_strings(blob) if key in PROMPTS and f"us:{key:06x}" not in known]
    print([r["id"] for r in rows if "よろしい" in r["jp"]][:5])
    selected = [dict(r,en=PROMPTS[int(r["id"][3:],16)],stage="proofread") for r in rows+extra if int(r["id"][3:],16) in PROMPTS]
    path = WORK/"translation/en/managed.json"
    entries = json.loads(path.with_suffix(".en.json").read_text(encoding="utf8")) if path.with_suffix(".en.json").exists() else selected
    built = relocate(blob,selected if args.seed else entries)
    if args.write:
        from scenario import QA
        if args.seed or not path.exists():
            path.write_text(json.dumps(selected,indent=2,ensure_ascii=False),encoding="utf8")
        dest = QA/ASSET
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(built)
        (WORK/"source/managed.json").write_text(json.dumps(rows,indent=2,ensure_ascii=False),encoding="utf8")


if __name__=="__main__":
    main()









