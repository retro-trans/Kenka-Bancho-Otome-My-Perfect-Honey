"""Draw the 180 taunt target cards from the correct fragments of each puzzle."""
from io import BytesIO
import json
import math
from PIL import Image, ImageDraw, ImageFont
from dialog import PATH, WORK, stream, check, decoder, etcpak
from tables import rows

# Card set number for each group in the taunt table. Entries keep the same order within a set.
SETS = (4,5,6,2,3,1,9,7,8)
W,H = 1024,512
LEFT,RIGHT = 60,940
ANGLE = 14


def sentences(env, expected):
    """Read the answers back from the translated table so cards always match the options."""
    found = {}
    # UnityPy still reads the source script here, so use the text queued for this build.
    table = next(expected[o.path_id] for o in env.objects if o.type.name=="TextAsset" and o.peek_name()=="tanka")
    for row in rows("tanka",table):
        if row["score"]==1:
            _,group,puzzle,column,_ = row["id"].split(":")
            parts = found.setdefault(f"T{SETS[int(group)]:02d}_{int(puzzle)+1:02d}",{})
            check(int(column) not in parts,"Two correct answers "+row["id"])
            parts[int(column)] = " ".join(row["jp"].split())
            check(parts[int(column)].isascii(),"Untranslated taunt "+row["id"])
    check(len(found)==180 and all(sorted(p)==[0,1,2] for p in found.values()),"Incomplete taunt answers")
    return {name:[p[0],p[1],p[2]] for name,p in found.items()}


def split(parts, face):
    words = " ".join(parts).split()
    options = [(" ".join(words[:i])," ".join(words[i:])) for i in range(1,len(words))]
    # The second line is indented, so it should be the shorter one.
    return min(options,key=lambda pair:max(face.getlength(pair[0]),face.size*1.5+face.getlength(pair[1])))


def draw(original, parts, fontdata):
    box = original.getchannel("A").point(lambda v:255*(v>40)).getbbox()
    check(box is not None,"Empty card")
    slope = math.tan(math.radians(ANGLE))
    for size in range(78,30,-2):
        face = ImageFont.truetype(BytesIO(fontdata),size)
        first,second = split(parts,face)
        indent = size*3//2
        width = round(max(face.getlength(first),indent+face.getlength(second)))+8
        height = round(size*2.3)
        tile = Image.new("L",(width,height))
        pen = ImageDraw.Draw(tile)
        pen.text((4,size),first,font=face,fill=255,anchor="ls")
        pen.text((4+indent,round(size*2.05)),second,font=face,fill=255,anchor="ls")
        tile = tile.rotate(ANGLE,resample=Image.Resampling.BICUBIC,expand=True)
        tile = tile.crop(tile.getbbox())
        if LEFT+tile.width<=RIGHT:
            break
    else:
        raise ValueError("Card text too long: "+" ".join(parts))
    # Follow the slanted band so longer lines stay centered between the wires.
    shift = LEFT+tile.width/2-(box[0]+box[2])/2
    top = round((box[1]+box[3])/2-shift*slope-tile.height/2)
    check(0<=top and top+tile.height<=H,"Card text outside texture")
    alpha = Image.new("L",(W,H))
    alpha.paste(tile,(LEFT,top))
    im = Image.new("RGBA",(W,H),"white")
    im.putalpha(alpha)
    return im,size


def append(env, atlas, expected):
    fontdata = bytes(next(o.read() for o in env.objects if o.type.name=="Font").m_FontData)
    text = sentences(env,expected)
    cards = {o.peek_name():o for o in env.objects if o.type.name=="Texture2D" and o.peek_name() in text}
    check(cards.keys()==text.keys(),"Missing taunt cards")
    labels = []
    out = bytearray(atlas)
    out += b"\0"*(-len(out)%16)
    preview = Image.new("RGB",(200*12,100*15),"#204060")
    for index,name in enumerate(sorted(cards)):
        obj = cards[name]
        tex = obj.read()
        info = tex.m_StreamData
        check((tex.m_Width,tex.m_Height,tex.m_TextureFormat)==(W,H,29),"Unexpected card "+name)
        raw = decoder.unpack_crunch(stream(PATH,info.offset,info.size))
        original = Image.frombytes("RGBA",(W,H),decoder.decode_bc3(raw,W,H),"raw","BGRA").transpose(Image.Transpose.FLIP_TOP_BOTTOM)
        im,size = draw(original,text[name],fontdata)
        data = etcpak.compress_bc3(im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes("raw","RGBA"),W,H)
        check(len(data)==W*H,"Unexpected card size")
        info.offset,info.size = 1035272192+len(out),len(data)
        tex.m_TextureFormat = 12
        tex.m_CompleteImageSize = len(data)
        tex.save()
        expected[obj.path_id] = obj.data
        out += data
        thumb = im.resize((200,100),Image.Resampling.LANCZOS)
        preview.paste(thumb,(index%12*200,index//12*100),thumb)
        labels.append(dict(id=name,path_id=obj.path_id,en=" ".join(text[name]),size=size))
    preview.save(WORK/"qa"/"taunt-cards.png")
    (WORK/"ui"/"taunt-cards.json").write_text(json.dumps(labels,indent=2),encoding="utf8")
    print(len(labels),"taunt cards, font size",min(r["size"] for r in labels),"to",max(r["size"] for r in labels))
    return bytes(out)
