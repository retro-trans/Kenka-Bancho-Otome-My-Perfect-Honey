"""Read Unity asset headers from the installed PSARC without unpacking media files."""
import argparse
from collections import Counter
import json
from pathlib import Path
import struct
import zlib

from title import WORK, check, sha
import sys
sys.path.insert(0, str(WORK / "qa/python"))
import UnityPy
APP = WORK / "emulator/vita3k-headless/portable/fs/ux0/app/PCSG01042"


def archive(path):
    with path.open("rb") as fp:
        magic, revision, codec, toc, stride, count, blocksize, flags = struct.unpack(">4sI4s5I",fp.read(32))
        check((magic,codec,stride,blocksize,flags) == (b"PSAR",b"zlib",30,65536,0),"Unexpected PSARC")
        entries = [fp.read(stride) for _ in range(count)]
        blocks = fp.read(toc-fp.tell())

        def read(entry):
            index = int.from_bytes(entry[16:20],"big")
            left = int.from_bytes(entry[20:25],"big")
            offset = int.from_bytes(entry[25:30],"big")
            check(offset >= toc, "Invalid file offset")
            fp.seek(offset)
            data = bytearray()
            while left:
                n = min(blocksize,left)
                check(index*2+2 <= len(blocks),"Invalid block index")
                size = struct.unpack_from(">H",blocks,index*2)[0] or blocksize
                chunk = fp.read(size)
                value = chunk if size == n else zlib.decompress(chunk)
                check(len(value) == n,"Invalid block length")
                data.extend(value)
                left -= n
                index += 1
            return bytes(data)

        names = read(entries[0]).decode().splitlines()
        check(len(names)==count-1,"Invalid archive listing")
        for name,entry in zip(names,entries[1:]):
            if name.endswith((".resS", ".resource")) or "/Resources/" in name:
                continue
            yield name, read(entry)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    manifest = []
    totals = Counter()
    for name, data in archive(APP/"archive.psarc"):
        env = UnityPy.load(data)
        found = []
        for obj in env.objects:
            kind = obj.type.name
            totals[kind] += 1
            if kind in {"Font","TextAsset","Texture2D","Sprite","Material","MonoBehaviour"}:
                found.append(dict(id=obj.path_id,kind=kind,name=obj.peek_name(),size=obj.byte_size))
        manifest.append(dict(path=name,sha256=sha(data),assets=found))
    print(len(manifest),"files",totals.most_common(12))
    for kind in ("Font","TextAsset","Texture2D"):
        assets = [(f["path"],a["name"]) for f in manifest for a in f["assets"] if a["kind"]==kind]
        print(kind,len(assets),ascii(assets[:10]))
    if args.write:
        (WORK/"source/unity.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")


if __name__ == "__main__":
    main()


