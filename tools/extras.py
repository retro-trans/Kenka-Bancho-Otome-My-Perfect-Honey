"""Draw the translated tab labels and page titles in the Extras screens."""
import argparse
from pathlib import Path
from io import BytesIO
import json
from PIL import Image, ImageFont, ImageDraw
from scenario import APP, QA, WORK, PATH, archive, check, sha, UnityPy
from routes import read, write, caption
from repack import RESOURCES
from menu import ATLAS

SOURCES = {
    Path("Media/sharedassets8.assets.resS"):"b398589c95e22f6763ee81175617e27b532f4149311e124a479fffac50fa8982",
    Path("Media/sharedassets15.assets.resS"):"2385a69e4bad005424d9dbdbe94b2b63a505a76878ec008b32ea09ef9c32a54b",
    Path("Media/sharedassets16.assets.resS"):"e6711456ff8b99c93d5992bb3b2c1c83f58ac6b50b7ef26127a1bb67876002d9"
}
EXTRAS = {"si-n":"Replay","ongaku":"Music","douga":"Movies","gazousyu":"Gallery"}
REPLAY = {"toto":"Totomaru","kon":"Konparu","kira":"Rintaro Kira","mira":"Yuta Mirako",
          "hou":"Houoh","hoka":"Other"}


def tab(im,center,angle,width,height,word,face,color,fill):
    tile = Image.new("RGBA",(width,height),fill)
    if word:
        caption(tile,word,(3,2,width-3,height-2),face,color,center=True)
    tile = tile.rotate(angle,expand=True,resample=Image.Resampling.BICUBIC)
    x,y = center
    pos = (x-tile.width//2,y-tile.height//2)
    alpha = im.getchannel("A").crop((*pos,pos[0]+tile.width,pos[1]+tile.height))
    from PIL import ImageChops
    tile.putalpha(ImageChops.multiply(tile.getchannel("A"),alpha))
    im.alpha_composite(tile,pos)


def extras(im,face):
    labels = []
    for key,centers,angle,fill in [
        ("si-n",[(134,87),(405,249)],0,"#b8d2ea"),
        ("ongaku",[(643,263),(643,369)],5,"#dca9d1"),
        ("douga",[(413,353),(880,521)],11,"#b8d394"),
        ("gazousyu",[(635,505),(400,503)],25,"#f4e696")]:
        for i,center in enumerate(centers):
            tab(im,center,angle,150,48,EXTRAS[key] if not i else "",face,"black" if not i else "#746f70",fill)
            if i:
                shift = {"si-n":49,"ongaku":49,"douga":49,"gazousyu":55}[key]
                tab(im,(center[0]+shift,center[1]-round(shift*angle/60)),angle,50,36,EXTRAS[key],face,"#746f70",fill)
            labels.append(dict(id="extra_"+key+("_off" if i else "_on"),en=EXTRAS[key],center=center))
    return labels


def replay(im,face):
    labels = []
    for key,centers,fill in [
        ("kon",[(435,629),(54,401)],"#92d8cd"),
        ("kira",[(182,448),(309,629)],"#8dc2e5"),
        ("mira",[(54,514),(183,628)],"#d9c0ea"),
        ("hou",[(308,741),(54,743)],"#e89499"),
        ("toto",[(309,854),(411,943)],"#f6bb95"),
        ("hoka",[(54,628),(438,855)],"#efb1ba")]:
        for i,center in enumerate(centers):
            tab(im,center,-6,102,32,REPLAY[key] if not i else "",face,"black",fill)
            if i:
                word = {"kira":"Kira","mira":"Mirako"}.get(key,REPLAY[key])
                tab(im,(center[0]+28,center[1]+3),-6,45,24,word,face,"#494949",fill)
            labels.append(dict(id="scene_kyara_"+key+("_off" if i else "_on"),en=REPLAY[key],center=center))
    return labels


def page(im,face,title):
    pen = ImageDraw.Draw(im)
    pen.polygon([(0,0),(103,0),(125,24),(108,109),(24,115),(0,85)],
                fill={"Music":"#eac5e2","Replay":"#afd6f5","Movies":"#b7d490"}[title])
    caption(im,title,(6,34,113,78),face,"#4d391a",center=True)
    if title=="Music":
        labels = [("D-Pad Select",192,299),("O Play / Pause",309,447),("Square Mode",460,604),("X Stop / Back",616,763)]
    else:
        labels = [("D-Pad Select",329,440),("O OK",456,527),("X Back",550,643)]
    pen.rectangle((labels[0][1]-5,497,labels[-1][2]+4,529),fill="#f7f5ee")
    for word,x,r in labels:
        caption(im,word,(x,501,r,525),face,"#906125",center=True)


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    env = UnityPy.load(dict(archive(PATH))[RESOURCES])
    face = next(o.read() for o in env.objects if o.type.name=="Font")
    face = ImageFont.truetype(BytesIO(bytes(face.m_FontData)),40)
    target = QA/ATLAS
    stream = bytearray((target if target.exists() else APP/ATLAS).read_bytes())
    im = read(stream,0,1024,1024)
    labels = extras(im,face)
    cover = im.crop((0,593,386,1024))
    label = Image.new("RGBA",(205,32))
    caption(label,"Shishiku Academy",(2,3,203,29),face,"#edbc5e",center=True)
    label = label.rotate(5,expand=True,resample=Image.Resampling.BICUBIC)
    pen = ImageDraw.Draw(cover)
    pen.polygon([(90,257),(280,241),(282,276),(92,292)],fill="#263b50")
    cover.alpha_composite(label,(84,241))
    im.paste(cover,(0,593))
    if args.write:
        cover.save(QA/"extras-cover.png")
    write(stream,0,im)
    print("Extras",sha(stream),labels[:2])
    if args.write:
        check(target.exists(),"Run menu.py first")
        target.write_bytes(stream)
        bg = Image.new("RGBA",im.size,"#555555")
        bg.alpha_composite(im)
        bg.crop((0,0,980,590)).save(QA/"extras.png")
    for rel,expected in SOURCES.items():
        stream = bytearray((APP/rel).read_bytes())
        check(sha(stream)==expected,"Unexpected extras data")
        title,offset = {"sharedassets8.assets.resS":("Movies",267132),
                        "sharedassets15.assets.resS":("Music",151628),
                        "sharedassets16.assets.resS":("Replay",2097152)}[rel.name]
        im = read(stream,offset,960,544)
        page(im,face,title)
        write(stream,offset,im)
        if title=="Movies":
            import cv2
            movie = cv2.VideoCapture(str(QA/"Media/StreamingAssets/opening.mp4"))
            try:
                movie.set(cv2.CAP_PROP_POS_FRAMES,2550)
                ok,frame = movie.read()
                check(ok,"Missing opening title frame")
            finally:
                movie.release()
            still = Image.fromarray(cv2.cvtColor(frame,cv2.COLOR_BGR2RGB))
            thumb = still.resize((197,113),Image.Resampling.LANCZOS).convert("RGBA")
            write(stream,89044,thumb)
            check(read(stream,89044,197,113).tobytes()==thumb.tobytes(),"Opening thumbnail mismatch")
            if args.write:
                thumb.save(QA/"opening-thumb.png")
        if title=="Replay":
            tabs = read(stream,0,512,1024)
            labels += replay(tabs,face)
            write(stream,0,tabs)
        print(rel,sha(stream))
        if args.write:
            (QA/rel).write_bytes(stream)
            im.save(QA/(title.lower()+".png"))
            if title=="Replay":
                bg = Image.new("RGBA",tabs.size,"#555555")
                bg.alpha_composite(tabs)
                bg.save(QA/"replay-tabs.png")
    if args.write:
        (WORK/"ui/extras.json").write_text(json.dumps(labels,indent=2),encoding="utf8")


if __name__=="__main__":
    main()



