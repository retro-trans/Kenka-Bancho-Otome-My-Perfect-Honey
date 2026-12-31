"""Raise the dialogue box limit from 100 to 200 characters.

The ruby text helper keeps 200 glyph positions. It ran after the shadow, which doubles the glyphs,
so a box over 100 characters failed to draw and went blank. Running it before the shadow fixes that.
"""
import struct
from title import check

SCENE = "Media/level7"
OBJECT, SHADOW, RUBY = 26, 285, 286
LIMIT = 200


def reorder(source):
    import UnityPy
    data = source[SCENE]
    item = next(o for o in UnityPy.load(data).objects if o.path_id==OBJECT)
    raw = bytearray(item.get_raw_data())
    count = struct.unpack_from("<i",raw)[0]
    parts = [struct.unpack_from("<iiq",raw,4+16*i) for i in range(count)]
    check([p[2] for p in parts[-2:]]==[SHADOW,RUBY],"Unexpected dialogue components")
    at = 4+16*(count-2)
    raw[at:at+32] = raw[at+16:at+32]+raw[at:at+16]
    out = bytearray(data)
    check(out[item.byte_start:item.byte_start+item.byte_size]==item.get_raw_data(),"Unexpected object offset")
    out[item.byte_start:item.byte_start+item.byte_size] = raw
    check(sum(a!=b for a,b in zip(data,out))<=32,"Dialogue scene changed elsewhere")
    return {SCENE:bytes(out)}


def longest(rows, name="W"*12):
    """Largest box in characters, joining text rows on neighbouring lines."""
    best = (0,"")
    box = last = None
    for row in rows:
        if row["kind"]!="text":
            continue
        text = row["jp"].replace("[主人公]",name)
        if last==row["line"]-1:
            box += 1+len(text)
        else:
            box = len(text)
            first = row["id"]
        last = row["line"]
        best = max(best,(box,first))
    return best
