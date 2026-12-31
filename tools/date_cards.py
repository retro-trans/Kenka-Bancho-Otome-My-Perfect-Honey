"""Translate the calendar labels in the shared scene transition atlas."""
import argparse
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from dialog import decoder, etcpak
from routes import caption
from scenario import APP, QA, PATH, WORK, archive, check, sha, UnityPy
from repack import RESOURCES

MEMBER = "Media/sharedassets7.assets"
ASSET = Path(MEMBER+".resS")
SOURCE = "9de95879c160ab1e379415ad50835087cacad8dabef90234ef7c2c9982b41027"
META = "68853394ad479a7a468c97def1fc3457bfc6f502aaef9154c31fa9a2ea8b08d7"
LABELS = {"text_month":"/", "text_day":"", "text_asa":"AM",
          "text_hiru":"Noon", "text_yuu":"Eve", "text_yoru":"Night"}


def decode(raw):
    pixels = decoder.decode_bc3(raw,512,512)
    return Image.frombytes("RGBA",(512,512),pixels,"raw","BGRA").transpose(Image.Transpose.FLIP_TOP_BOTTOM)


def history(meta, stream, face):
    env = UnityPy.load(meta)
    obj = next(o for o in env.objects if o.path_id==4)
    tex = obj.read()
    info = tex.m_StreamData
    check((info.offset,info.size,tex.m_TextureFormat)==(0,67419,29),"Unexpected history format")
    raw = decoder.unpack_crunch(stream[:info.size])
    check(sha(raw)=="f40d523778cf03204eb2d66a30eb043d74eb13083ef14b15f3a9bfb447547f7b","Wrong history atlas")
    im = Image.frombytes("RGBA",(1024,512),decoder.decode_bc3(raw,1024,512),"raw","BGRA").transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    box = (0,176,522,200)
    im.paste((0,0,0,0),box)
    for label,x,r in [("D-Pad Select",0,104),("O Play Voice",115,232),("X Back",264,346),("Triangle Rewind",366,522)]:
        caption(im,label,(x,179,r,197),face,"white",center=True)
    enc = etcpak.compress_bc3(im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes(),1024,512)
    data = bytearray(raw)
    for row in range(78,84):
        left = row*4096
        right = left+131*16
        data[left:right] = enc[left:right]
    old = obj.get_raw_data()
    tex.m_TextureFormat = 12
    tex.m_CompleteImageSize = len(data)
    info.offset = len(stream)
    info.size = len(data)
    tex.save()
    check(meta.count(old)==1 and len(old)==len(obj.data),"Unexpected history metadata")
    changed = meta.replace(old,obj.data)
    restored = next(o for o in UnityPy.load(changed).objects if o.path_id==4).read()
    check(restored.m_StreamData.offset==len(stream) and restored.m_StreamData.size==len(data)
          and restored.m_TextureFormat==12,"History readback failed")
    return changed,stream+data


def build(meta, face):
    stream = (APP/ASSET).read_bytes()
    check(sha(stream)==SOURCE and sha(meta)==META,"Unexpected date atlas")
    env = UnityPy.load(meta)
    obj = next(o for o in env.objects if o.path_id==5)
    texture = obj.read()
    info = texture.m_StreamData
    check((info.offset,info.size,texture.m_TextureFormat)==(67420,18639,29),"Bad date texture")
    original = decoder.unpack_crunch(stream[info.offset:info.offset+info.size])
    check(len(original)==512*512,"Bad date payload")
    image = decode(original)
    boxes = {}
    for o in env.objects:
        if o.type.name!="Sprite":
            continue
        sprite = o.read(check_read=False)
        if sprite.m_Name not in LABELS:
            continue
        check(sprite.m_RD.texture.path_id==5,"Wrong sprite texture")
        rect = sprite.m_RD.textureRect
        x,y,w,h = map(round,(rect.x,rect.y,rect.width,rect.height))
        box = (x,512-y-h,x+w,512-y)
        boxes[sprite.m_Name] = box
        image.paste((0,0,0,0),box)
        label = LABELS[sprite.m_Name]
        if label:
            if label == "/":
                caption(image,label,box,face,center=True)
            else:
                bounds = face.getbbox(label)
                tile = Image.new("RGBA",(bounds[2]-bounds[0],bounds[3]-bounds[1]))
                ImageDraw.Draw(tile).text((-bounds[0],-bounds[1]),label,font=face,fill="white")
                height = {"AM":30,"Noon":22,"Eve":25,"Night":21}[label]
                tile = tile.resize((w-2,height),Image.Resampling.LANCZOS)
                image.alpha_composite(tile,(x+1,512-y-h+(h-height)//2))
        print(sprite.m_Name,box,label)
    check(boxes.keys()==LABELS.keys(),"Missing date label")
    encoded = etcpak.compress_bc3(image.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes(),512,512)
    raw = bytearray(original)
    for x,y,r,b in boxes.values():
        for row in range((512-b)//4,(512-y+3)//4):
            left = row*2048+x//4*16
            right = row*2048+(r+3)//4*16
            raw[left:right] = encoded[left:right]
    texture.m_TextureFormat = 12
    texture.m_CompleteImageSize = len(raw)
    info.offset = len(stream)
    info.size = len(raw)
    texture.save()
    # Preserve the original serialized header and all other object bytes.
    before = UnityPy.load(meta)
    old = next(o for o in before.objects if o.path_id==5).get_raw_data()
    new = obj.data
    check(meta.count(old)==1 and len(old)==len(new),"Unexpected texture layout")
    changed = meta.replace(old,new)
    restored = next(o for o in UnityPy.load(changed).objects if o.path_id==5).read()
    check(restored.m_StreamData.offset==len(stream) and restored.m_StreamData.size==len(raw)
          and restored.m_TextureFormat==12,"Date texture readback failed")
    print("Date metadata",sha(changed),"stream",sha(stream+raw))
    return changed,stream+raw


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    data = dict(archive(PATH))
    env = UnityPy.load(data[RESOURCES])
    face = next(o.read() for o in env.objects if o.type.name=="Font")
    face = ImageFont.truetype(BytesIO(bytes(face.m_FontData)),48)
    meta,stream = build(data[MEMBER],face)
    meta,stream = history(meta,stream,face)
    print("History metadata",sha(meta),"stream",sha(stream))
    if args.write:
        dest = QA/ASSET
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(stream)
        (QA/"date.assets").write_bytes(meta)
        bg = Image.new("RGBA",(512,512),"#282828")
        bg.alpha_composite(decode(stream[-786432:-524288]))
        bg.save(QA/"dates.png")


if __name__=="__main__":
    main()



