"""Translate gallery headers, tab captions, character cards and viewer controls."""
import argparse
from io import BytesIO
from pathlib import Path
import json
from PIL import Image, ImageDraw, ImageFont
from scenario import APP, QA, PATH, WORK, archive, check, sha, UnityPy
from repack import RESOURCES
from routes import caption, read, write
from extras import tab

ASSET = Path("Media/sharedassets14.assets.resS")
SOURCE = "c208ae0f02aa391175f98cad1d03c1fb19de069ca083726e3c2890a1947df1cd"
CARDS = [
    (9437184, "Other"), (9873184, "Yuta Mirako"),
    (10616752, "Totomaru Minowa"), (11052752, "Takayuki Konparu"),
    (13577712, "Rintaro Kira"), (14013712, "Houoh Onigashima")
]


def card(im, name, face):
    pixels = im.load()
    for y in range(278, 308):
        for x in range(127, 250):
            r,g,b,a = pixels[x,y]
            if abs(r-195)<5 and abs(g-159)<5 and abs(b-105)<5:
                pixels[x,y] = (r,g,b,0)
    caption(im,name,(133,282,247,302),face,"#ae7931",center=True)
    red = (229,0,18,255)
    for y in range(173,262):
        for x in range(157,247):
            r,g,b,a = pixels[x,y]
            if (x-202)**2+(y-217)**2<44**2 and r>185 and g<30 and b<40:
                pixels[x,y] = (r,g,b,0)
    # A few stamp letters are baked into the portrait on the Mirako card.
    if name=="Yuta Mirako":
        for y in range(175,192):
            for x in range(177,224):
                if pixels[x,y][3]==0:
                    for dx in range(1,11):
                        nearby = [pixels[x+d,y] for d in (-dx,dx) if pixels[x+d,y][3]==255 and pixels[x+d,y][1]>40]
                        if nearby:
                            pixels[x,y] = nearby[0]
                            break
    stamp = Image.new("RGBA",(86,86))
    pen = ImageDraw.Draw(stamp)
    pen.ellipse((4,4,82,82),fill=(255,248,232,225),outline=red,width=2)
    pen.line((6,43,80,43),fill=red,width=2)
    caption(stamp,"Shishiku",(11,21,75,40),face,red,center=True)
    caption(stamp,"Academy",(11,46,75,63),face,red,center=True)
    im.alpha_composite(stamp.rotate(-16,resample=Image.Resampling.BICUBIC),(159,174))


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    blob = bytearray((APP/ASSET).read_bytes())
    check(sha(blob)==SOURCE,"Wrong gallery stream")
    env = UnityPy.load(dict(archive(PATH))[RESOURCES])
    font = next(o.read() for o in env.objects if o.type.name=="Font")
    face = ImageFont.truetype(BytesIO(bytes(font.m_FontData)),40)
    bg = read(blob,11488752,960,544)
    pen = ImageDraw.Draw(bg)
    pen.polygon([(0,0),(101,0),(124,26),(111,112),(25,116),(0,86)],fill="#efe7b1")
    caption(bg,"Gallery",(5,23,115,87),face,"#48391f",center=True)
    pen.rectangle((331,493,644,532),fill="#f6f5f1")
    for word,x,r in [("D-Pad Select",334,442),("O OK",459,522),("X Back",552,641)]:
        caption(bg,word,(x,500,r,526),face,"#9b722f",center=True)
    write(blob,11488752,bg)
    tabs = read(blob,0,512,512)
    for word,x,y,color,active in [
        ("Konparu",58,105,"#95d1c4",False),("Kira",54,195,"#8fc0e0",False),
        ("Mirako",54,285,"#d1badd",False),("Houoh",54,375,"#e29297",False),
        ("Other",54,465,"#efadae",False),("Totomaru",178,463,"#f4c49e",False),
        ("Mirako",178,150,"#d9c3e4",True),("Kira",180,261,"#92c8ea",True),
        ("Konparu",180,375,"#9edaca",True),("Totomaru",308,240,"#f9d1af",True),
        ("Houoh",308,351,"#e5989c",True),("Other",308,466,"#f2b9b9",True)]:
        tab(tabs,(x,y),-6,106,35,word if active else "",face,"black",color)
        if not active:
            tab(tabs,(x+28,y+3),-6,44,26,word,face,"#474747",color)
    write(blob,0,tabs)
    controls = read(blob,10309184,818,94)
    ImageDraw.Draw(controls).rectangle((62,47,755,85),fill=(0,0,0,0))
    for word,x,r in [("L / R Image",68,231),("O Variant",245,358),("Triangle Replay",375,524),
                     ("Square Hide",540,655),("X Back",676,752)]:
        caption(controls,word,(x,51,r,78),face,"white",stroke=2,center=True)
    write(blob,10309184,controls)
    preview = Image.new("RGB",(750,872),"#f7f5ee")
    for i,(offset,name) in enumerate(CARDS):
        im = read(blob,offset,250,436)
        card(im,name,face)
        write(blob,offset,im)
        preview.paste(im,(i%3*250,i//3*436),im)
    check(len(blob)==14449712,"Unexpected file size")
    print(ASSET,sha(blob))
    if args.write:
        (QA/ASSET).write_bytes(blob)
        preview.save(QA/"gallery-cards.png")
        tabs.save(QA/"gallery-tabs.png")
        bg.save(QA/"gallery.png")
        controls.save(QA/"gallery-controls.png")
        labels = [dict(id="gallery_"+name,offset=pos,box=[133,282,247,302],en=name)
                  for pos,name in CARDS]
        labels += [dict(id="gallery_stamp",box=[154,168,250,264],en="Shishiku Academy"),
                   dict(id="gallery_title",offset=11488752,box=[5,23,115,87],en="Gallery"),
                   dict(id="gallery_controls",offset=10309184,box=[62,47,755,85],
                        en="L / R Image, O Variant, Triangle Replay, Square Hide, X Back")]
        (WORK/"ui/gallery.json").write_text(json.dumps(labels,indent=2),encoding="utf8")


if __name__=="__main__":
    main()



