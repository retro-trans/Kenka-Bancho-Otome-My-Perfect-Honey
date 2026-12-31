"""Edit the yes/no buttons in the crunched dialogue atlas."""
import argparse
from io import BytesIO
import struct
import zlib
from PIL import Image, ImageDraw, ImageFont

from unity_assets import APP, UnityPy, archive, check, sha
from title import WORK
PATH = APP/"archive.psarc"
from repack import RESOURCES
from routes import caption
import texture2ddecoder as decoder
import etcpak

STREAM = "Media/resources.assets.resS"


def stream(path, offset, length):
    with path.open("rb") as f:
        toc, stride, count, block = struct.unpack_from(">4I",f.read(32),12)
        entries = [f.read(stride) for _ in range(count)]
        sizes = f.read(toc-f.tell())
        f.seek(int.from_bytes(entries[0][25:30],"big"))
        names = zlib.decompress(f.read(int.from_bytes(sizes[:2],"big"))).decode().splitlines()
        entry = entries[names.index(STREAM)+1]
        start = int.from_bytes(entry[16:20],"big")
        pos = int.from_bytes(entry[25:30],"big")
        end = (offset+length+block-1)//block
        result = bytearray()
        for index in range(end):
            n = struct.unpack_from(">H",sizes,(start+index)*2)[0] or block
            if index>=offset//block:
                f.seek(pos)
                raw = f.read(n)
                result.extend(raw if n==block else zlib.decompress(raw))
            pos+=n
        rel = offset%block
        return bytes(result[rel:rel+length])


def decode(data):
    return Image.frombytes("RGBA",(1024,512),decoder.decode_bc3(data,1024,512),"raw","BGRA").transpose(Image.Transpose.FLIP_TOP_BOTTOM)


def paint(env):
    obj = next(o for o in env.objects if o.type.name=="Texture2D" and o.path_id==11)
    atlas = obj.read()
    info = atlas.m_StreamData
    source = stream(PATH,info.offset,info.size)
    check(sha(source)=="f4062a6ec70ffe5f165254f36f563121a39f5141e06e946e5c4e7d249fcb3efd","Wrong atlas")
    original = decoder.unpack_crunch(source)
    im = decode(original)
    face = next(o.read() for o in env.objects if o.type.name=="Font")
    face = ImageFont.truetype(BytesIO(bytes(face.m_FontData)),44)
    boxes = [(39,94,102,124,"Yes",True),(180,187,260,215,"No",True),
             (24,160,115,191,"No",False),(32,208,110,238,"Yes",False)]
    for x,y,r,b,label,active in boxes:
        box = (x,y,r,b)
        im.paste((0,0,0,0),box)
        inner = (x+5,y+4,r-5,b-4)
        if not active:
            inner = (x+8,y+6,r-8,b-6)
        caption(im,label,inner,face,"black" if active else "#c29c64",stroke=3 if active else 0,
                edge=("#ef909b" if label=="Yes" else "#83b5ee"),center=True)
    raw = im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes("raw","RGBA")
    compressed = etcpak.compress_bc3(raw,1024,512)
    data = bytearray(original)
    for x,y,r,b,label,active in boxes:
        for row in range((512-b)//4,(512-y+3)//4):
            left = row*4096+x//4*16
            right = row*4096+(r+3)//4*16
            data[left:right] = compressed[left:right]
    atlas.m_TextureFormat = 12
    atlas.m_CompleteImageSize = len(data)
    info.size = len(data)
    info.offset = 1035272192
    atlas.save()
    return bytes(data)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    env = UnityPy.load(dict(archive(PATH))[RESOURCES])
    atlas = next(o.read() for o in env.objects if o.type.name=="Texture2D" and o.path_id==11)
    info = atlas.m_StreamData
    check(info.offset==4576856 and info.size==89211,"Wrong dialogue atlas")
    blob = stream(PATH,info.offset,info.size)
    original = decoder.unpack_crunch(blob)
    image = decode(original)
    print(len(original),sha(blob))
    result = paint(env)
    print(len(result),sha(result))
    image = decode(result)
    if args.write:
        image.save(WORK/"qa/dialog-preview.png")


if __name__=="__main__":
    main()




