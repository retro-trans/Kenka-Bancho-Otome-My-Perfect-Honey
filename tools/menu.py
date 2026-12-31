"""Repaint ten title menu sprites in the loose ARGB32 atlas."""
import argparse
from io import BytesIO
import json
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

from scenario import APP, QA, WORK, PATH, archive, UnityPy, check, sha
from repack import RESOURCES

ATLAS = Path("Media/sharedassets6.assets.resS")
SOURCE = "a7b2d63aa6addb7e5edfa9d0f99ecbd0ed1761e0a6881128cf1d26e34481f06a"
LABELS = {"hazime":"New Game", "tsuduki":"Continue", "extra":"Extras",
          "option":"Options", "tokuten":"Bonus Videos"}


def paint(image, box, text, active, font):
    x, y, right, bottom = box
    width, height = right-x, bottom-y
    tile = Image.new("RGBA", (width,height))
    pen = ImageDraw.Draw(tile)
    bounds = font.getbbox(text,stroke_width=2)
    mask = Image.new("L",(bounds[2]-bounds[0],bounds[3]-bounds[1]))
    ImageDraw.Draw(mask).text((-bounds[0],-bounds[1]),text,font=font,fill=255)
    max_width = min(158,width-22) if active else width-7
    scale = min(max_width/mask.width,(32 if active else 21)/mask.height)
    mask = mask.resize(tuple(round(n*scale) for n in mask.size),Image.Resampling.LANCZOS)
    left = (width-mask.width)//2
    top = (height-mask.height)//2
    if active:
        pen.line((0,height*0.72,width,height*0.72),fill="black",width=3)
        pen.polygon([(left-9,top+3),(left+mask.width+7,top-6),
                     (left+mask.width+10,top+mask.height+5),(left-7,top+mask.height+8)],fill="black")
        tile.paste("white",(left,top,left+mask.width,top+mask.height),mask)
    else:
        for dx,dy,color in [(2,2,"black"),(0,0,"white")]:
            for ox,oy in [(-2,0),(2,0),(0,-2),(0,2),(-1,-1),(1,1),(-1,1),(1,-1)]:
                px,py = left+dx+ox,top+dy+oy
                tile.paste(color,(px,py,px+mask.width,py+mask.height),mask)
        tile.paste("black",(left,top,left+mask.width,top+mask.height),mask)
    image.paste(tile,box)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    original = (APP/ATLAS).read_bytes()
    check(sha(original)==SOURCE,"Wrong title stream")
    data = dict(archive(PATH))
    env = UnityPy.load(data["Media/sharedassets6.assets"])
    texture = next(o.read() for o in env.objects if o.type.name=="Texture2D" and "TITLE-" in o.peek_name())
    stream = texture.m_StreamData
    check((texture.m_TextureFormat,texture.m_Width,texture.m_Height,stream.offset,stream.size)==
          (5,2048,2048,4194304,16777216),"Unexpected title surface")
    font = next(o.read() for o in UnityPy.load(data[RESOURCES]).objects if o.type.name=="Font")
    font = ImageFont.truetype(BytesIO(bytes(font.m_FontData)),48)
    image = Image.frombytes("RGBA",(2048,2048),original[stream.offset:],"raw","ARGB").transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    from routes import caption
    logo = Image.new("RGBA",(438,152))
    pen = ImageDraw.Draw(logo)
    pen.polygon([(8,48),(421,24),(432,87),(16,102)],fill="#ecae28")
    pen.polygon([(10,44),(418,20),(424,83),(6,97)],fill="#171219")
    caption(logo,"KENKA BANCHO",(17,33,289,86),font,"white",center=True)
    caption(logo,"OTOME",(303,23,425,85),font,"#ee1340",stroke=2,edge="white",center=True)
    caption(logo,"MY PERFECT HONEY",(40,96,400,140),font,"#da0758",stroke=3,edge="white",center=True)
    image.paste(logo,(791,724))
    if args.write:
        logo.save(QA/"logo.png")
    preview = Image.new("RGB",(300,650),"#ffdd73")
    boxes = []
    for obj in sorted(env.objects,key=lambda o:o.path_id):
        if obj.type.name!="Sprite" or not obj.peek_name().startswith("tittle_moji_"):
            continue
        name = obj.peek_name()
        key, state = name.removeprefix("tittle_moji_").split("_")
        rd = obj.read(check_read=False).m_RD
        check(rd.texture.path_id==3,"Wrong atlas")
        rect = rd.textureRect
        x,y,w,h = map(round,(rect.x,rect.y,rect.width,rect.height))
        box = (x,2048-y-h,x+w,2048-y)
        paint(image,box,LABELS[key],state=="ON",font)
        tile = image.crop(box)
        preview.paste(tile,(0,len(boxes)*65),tile)
        boxes.append(dict(id=name,path_id=obj.path_id,box=box,en=LABELS[key]))
    check(len(boxes)==10,"Missing menu sprites")
    r,g,b,a = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM).split()
    built = original[:stream.offset]+Image.merge("RGBA",(a,r,g,b)).tobytes()
    check(len(built)==len(original),"Stream size changed")
    print("Menu",sha(built),[(r["id"],r["box"]) for r in boxes])
    if args.write:
        dest = QA/ATLAS
        dest.parent.mkdir(parents=True,exist_ok=True)
        dest.write_bytes(built)
        preview.save(QA/"menu.png")
        (WORK/"ui/title.json").write_text(json.dumps(boxes,indent=2),encoding="utf8")


if __name__=="__main__":
    main()



