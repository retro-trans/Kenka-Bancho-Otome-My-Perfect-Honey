"""Keep script numbers intact when UnityPy saves a serialized file.

UnityPy writes the script number of the first matching type for every object that shares it, so
some MonoBehaviours load as another class. The fix copies each number from the original table.
"""
import struct
from title import check

STRIDE = 28


def table(blob):
    """Object table as {path id: (entry offset, type id, class id, script number)} for format 15."""
    import UnityPy
    meta,_,version,start = struct.unpack_from(">4I",blob)
    check(version==15,"Unexpected serialized format")
    objects = UnityPy.load(bytes(blob)).file.objects
    order = list(objects.values())
    first = order[0]
    key = struct.pack("<qII",first.path_id,first.byte_start-start,first.byte_size)
    at = blob.find(key,20,20+meta)
    check(at>0 and blob.find(key,at+1,20+meta)<0,"Object table not found")
    out = {}
    for i,item in enumerate(order):
        pos = at+i*STRIDE
        path,offset,size,kind,group,script = struct.unpack_from("<qIIiHh",blob,pos)
        check((path,offset+start,size)==(item.path_id,item.byte_start,item.byte_size),"Object table mismatch")
        out[path] = (pos,kind,group,script)
    return out


def mismatches(source, built):
    before,after = table(source),table(built)
    check(before.keys()==after.keys(),"Changed object list")
    return [p for p in before if before[p][1:]!=after[p][1:]]


def restore(source, built):
    """Return built with the original script numbers."""
    before,after = table(source),table(built)
    check(before.keys()==after.keys(),"Changed object list")
    out = bytearray(built)
    for path,(pos,kind,group,script) in after.items():
        check(before[path][1:3]==(kind,group),"Changed object type "+str(path))
        struct.pack_into("<h",out,pos+18+4,before[path][3])
    check(not mismatches(source,bytes(out)),"Script numbers not restored")
    return bytes(out)
