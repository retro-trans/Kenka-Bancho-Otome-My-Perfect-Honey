"""Translate the options page and preserve sprite geometry and untouched BC3 blocks."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from PIL import Image, ImageFont, ImageDraw
from dialog import decoder, etcpak
from routes import caption, read, write
from scenario import APP, QA, WORK, PATH, archive, check, sha, UnityPy
from repack import RESOURCES

MEMBER = "Media/sharedassets12.assets"
ASSET = Path(MEMBER+".resS")
SOURCE = "4b90cf38315f2abcbf878a475e4e41a3377ea073de14a5bc130befb93472d3e0"
META = "86d03b9981d3f236f30c7678fa89fa98c046bed1209d5421a18e4c4da868e372"
NAMES = {"toto":"Totomaru","kon":"Konparu","kira":"Rintaro Kira","mira":"Yuta Mirako",
         "hika":"Hikaru","saka":"Sakaguchi","houo":"Houoh","sonota":"Others",
         "sys":"System Voice","random":"Random"}
FIELDS = {"sound_bgm":"Music Volume","sound_voice":"Voice Volume","sound_se":"Sound Effects",
          "sys_messagespeed":"Text Speed","sys_autospeed":"Auto Speed","sys_skipspeed":"Skip Speed",
          "sys_skipsmode":"Skip Mode","sys_window":"Text Box Opacity","sys_kaowin":"Player Portrait",
          "kidoku":"Read","kyousei":"All"}
HELP = {"sound_bgm":"Adjust the music volume.","sound_voice":"Adjust the voice volume.",
        "sound_se":"Adjust the sound effect volume.","sys_messagespeed":"Set how quickly the text appears.",
        "sys_autospeed":"Set the reading speed in Auto mode.","sys_skipspeed":"Set the text speed when skipping.",
        "sys_skipmode":"Skip all text or only text you've read.","sys_window":"Adjust the opacity of the text box.",
        "sys_kaowin":"Show or hide your portrait.","voice_syschara":"Choose a character for the system voice."}
GOLD = "#c29c64"


def label(name):
    key = name.removeprefix("settei_")
    if key.startswith("text_"):
        field = key[5:]
        if field in HELP:
            return HELP[field],"black"
        return "Play "+NAMES[field[6:]]+"'s voice." if field!="voice_sonota" else "Play other characters' voices.","black"
    if key.startswith("systemvoice_"):
        return NAMES[key[12:]],"black"
    field,state = key.rsplit("_",1)
    if field in FIELDS:
        return FIELDS[field],GOLD if state=="off" else "black"
    return NAMES[field[6:]],GOLD if state=="off" else "black"


def draw(im,box,message,color,face,help_text=False):
    x,y,r,b = box
    im.paste((0,0,0,0),box)
    if help_text:
        if b-y<=22:
            caption(im,message,(x+1,y+2,r-2,b-2),face,color)
            return
        words = message.split()
        lines = [words[0]]
        for word in words[1:]:
            if face.getlength(lines[-1]+" "+word) > r-x-4:
                lines.append(word)
            else:
                lines[-1] += " "+word
        check(len(lines)<=2,"Long help "+message)
        line_height = min((b-y)//len(lines),19)
        top = y+((b-y)-line_height*len(lines))//2
        for line in lines:
            bounds = face.getbbox(line)
            ImageDraw.Draw(im).text((x+1,top+1-bounds[1]),line,font=face,fill=color)
            top += line_height
    else:
        cap = min(b-y-3,21)
        top = (y+b-cap)//2
        caption(im,message,(x+3,top,r-3,top+cap),face,color,center=True)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    archive_data = dict(archive(PATH))
    meta = archive_data[MEMBER]
    stream = bytearray((APP/ASSET).read_bytes())
    check(sha(meta)==META and sha(stream)==SOURCE,"Unexpected configuration data")
    env = UnityPy.load(meta)
    face = next(o.read() for o in UnityPy.load(archive_data[RESOURCES]).objects if o.type.name=="Font")
    font = ImageFont.truetype(BytesIO(bytes(face.m_FontData)),32)
    small = font.font_variant(size=16)
    obj = next(o for o in env.objects if o.path_id==3)
    atlas = obj.read()
    info = atlas.m_StreamData
    check((info.offset,info.size,atlas.m_TextureFormat)==(15164,95772,29),"Wrong options atlas")
    raw = bytearray(decoder.unpack_crunch(stream[info.offset:info.offset+info.size]))
    im = Image.frombytes("RGBA",(1024,1024),decoder.decode_bc3(raw,1024,1024),"raw","BGRA").transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    boxes = []
    for o in env.objects:
        if o.type.name!="Sprite":
            continue
        sprite = o.read(check_read=False)
        name = sprite.m_Name
        if sprite.m_RD.texture.path_id!=3 or name.startswith(("settei_adjust","settei_ka-soru","settei_on_","settei_off_","settei_systemvoice_bg")):
            continue
        rect = sprite.m_RD.textureRect
        x,y,w,h = map(round,(rect.x,rect.y,rect.width,rect.height))
        box = (x,1024-y-h,x+w,1024-y)
        text,color = label(name)
        if name.endswith(("kidoku_on","kyousei_on")):
            im.paste((0,0,0,0),box)
            pen = ImageDraw.Draw(im)
            pen.polygon([(x+1,box[1]+10),(x+w-2,box[1]+4),(x+w-5,box[3]-7),(x+5,box[3]-2)],fill="#d76a40")
            caption(im,text,(x+6,box[1]+10,x+w-7,box[3]-8),font,color,center=True)
        else:
            help_text = name.startswith("settei_text_")
            draw(im,box,text,color,small if help_text else font,help_text)
        boxes.append(dict(id=name,path_id=o.path_id,box=box,en=text))
    print(len(boxes),"option labels",boxes[:2])
    encoded = etcpak.compress_bc3(im.transpose(Image.Transpose.FLIP_TOP_BOTTOM).tobytes(),1024,1024)
    for item in boxes:
        x,y,r,b = item["box"]
        for row in range((1024-b)//4,(1024-y+3)//4):
            left = row*4096+x//4*16
            right = row*4096+(r+3)//4*16
            raw[left:right] = encoded[left:right]
    page = read(stream,110936,960,544)
    pen = ImageDraw.Draw(page)
    pen.polygon([(0,0),(103,0),(125,24),(108,109),(24,115),(0,85)],fill="#b9e3df")
    caption(page,"Options",(6,34,113,78),font,"#4d391a",center=True)
    pen.rectangle((528,473,896,505),fill="#f7f5ee")
    for label_text,box in [("D-Pad Select",(532,475,627,502)),("O OK",(636,475,690,502)),
                           ("Triangle Reset",(699,475,805,502)),("X Back",(815,475,891,502))]:
        caption(page,label_text,box,font,"#906125",center=True)
    write(stream,110936,page)
    atlas.m_TextureFormat = 12
    atlas.m_CompleteImageSize = len(raw)
    info.offset,info.size = len(stream),len(raw)
    atlas.save()
    old = next(o for o in UnityPy.load(meta).objects if o.path_id==3).get_raw_data()
    check(meta.count(old)==1 and len(old)==len(obj.data),"Unexpected metadata layout")
    changed = meta.replace(old,obj.data)
    restored = next(o for o in UnityPy.load(changed).objects if o.path_id==3).read()
    check(restored.m_StreamData.offset==len(stream) and restored.m_StreamData.size==len(raw)
          and restored.m_TextureFormat==12,"Options texture readback failed")
    stream.extend(raw)
    print("Options",sha(changed),sha(stream))
    if args.write:
        dest = QA/ASSET
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(stream)
        (QA/"options.assets").write_bytes(changed)
        (WORK/"ui/options.json").write_text(json.dumps(boxes,indent=2),encoding="utf8")
        page.save(QA/"options-page.png")
        preview = Image.new("RGBA",im.size,"#f5f2ea")
        preview.alpha_composite(im)
        preview.save(QA/"options.png")


if __name__=="__main__":
    main()
