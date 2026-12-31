import struct, zlib
from title import check
RESOURCES = 'Media/resources.assets'

def repack(blob, new, atlas=None, replacements=None):
    replacements = {RESOURCES:new, **(replacements or {})}
    """Copy untouched PSARC blocks verbatim, changing only resource blocks and offsets."""
    toc, stride, count, blocksize = struct.unpack_from(">4I",blob,12)
    entries = [bytearray(blob[32+i*stride:32+(i+1)*stride]) for i in range(count)]
    sizes = blob[32+count*stride:toc]
    first = entries[0]
    start = int.from_bytes(first[25:30],"big")
    directory = blob[start:start+int.from_bytes(sizes[:2],"big")]
    if len(directory) != int.from_bytes(first[20:25], "big"):
        directory = zlib.decompress(directory)
    names = directory.decode().splitlines()
    check(len(names)==count-1,"Unexpected directory")
    blocks = bytearray()
    payload = bytearray()
    for name,entry in zip([""]+names,entries):
        index = int.from_bytes(entry[16:20],"big")
        length = int.from_bytes(entry[20:25],"big")
        offset = int.from_bytes(entry[25:30],"big")
        end = index+(length+blocksize-1)//blocksize
        entry[16:20]=(len(blocks)//2).to_bytes(4,"big")
        entry[25:30]=len(payload).to_bytes(5,"big")
        if name == "Media/resources.assets.resS" and atlas is not None:
            check(length==1035254344 and len(atlas)>=524288 and len(atlas)%4==0,"Wrong atlas size")
            packed = sizes[index*2:end*2]
            total = sum(n or blocksize for n, in struct.iter_unpack(">H",packed))
            last = int.from_bytes(packed[-2:],"big")
            check(last>0,"Expected compressed final block")
            raw = zlib.decompress(blob[offset+total-last:offset+total])
            check(len(raw)==length%blocksize,"Invalid stream tail")
            blocks.extend(packed[:-2])
            payload.extend(blob[offset:offset+total-last])
            tail = raw.ljust(blocksize,b"\0")+atlas
            entry[20:25]=(length-len(raw)+len(tail)).to_bytes(5,"big")
            for i in range(0,len(tail),blocksize):
                chunk = tail[i:i+blocksize]
                encoded = zlib.compress(chunk,9)
                if len(encoded)>=blocksize:
                    encoded = chunk
                blocks.extend(struct.pack(">H",len(encoded)%blocksize))
                payload.extend(encoded)
            continue
        if name not in replacements:
            packed = sizes[index*2:end*2]
            total = sum(n or blocksize for n, in struct.iter_unpack(">H",packed))
            blocks.extend(packed)
            payload.extend(blob[offset:offset+total])
            continue
        new = replacements[name]
        entry[20:25]=len(new).to_bytes(5,"big")
        for i in range(0,len(new),blocksize):
            part = new[i:i+blocksize]
            packed = zlib.compress(part,9)
            if len(packed)>=len(part):
                packed = part
            blocks.extend(struct.pack(">H",len(packed)%blocksize))
            payload.extend(packed)
    header = bytearray(blob[:32])
    size = 32+count*stride+len(blocks)
    struct.pack_into(">I",header,12,size)
    for entry in entries:
        entry[25:30]=(size+int.from_bytes(entry[25:30],"big")).to_bytes(5,"big")
    return bytes(header+b"".join(entries)+blocks+payload)




