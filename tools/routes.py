"""English route and character selectors for the two fixed-size Unity streams."""
import argparse
from io import BytesIO
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from scenario import APP, QA, PATH, archive, UnityPy, check, sha
from repack import RESOURCES

SOURCES = {
    Path("Media/sharedassets10.assets.resS"): "6e157797e55a8ffd7a2cf20d7658c446dce950209966b91a6b71970802ea5e35",
    Path("Media/sharedassets11.assets.resS"): "4b279b7be484135d9a882a72ef19bd33e7c1ed07ecd032aa14ae0e4e86208d29"
}


def read(blob, offset, width, height, rgb=False):
    size = width*height*(3 if rgb else 4)
    style = "RGB" if rgb else "ARGB"
    return Image.frombytes("RGB" if rgb else "RGBA",(width,height),blob[offset:offset+size],
                           "raw",style).transpose(Image.Transpose.FLIP_TOP_BOTTOM)


def write(blob, offset, image):
    flipped = image.transpose(Image.Transpose.FLIP_TOP_BOTTOM)
    if image.mode=="RGBA":
        r,g,b,a = flipped.split()
        flipped = Image.merge("RGBA",(a,r,g,b))
    data = flipped.tobytes()
    blob[offset:offset+len(data)] = data


def caption(im, text, box, face, color="white", stroke=0, edge="black", center=False):
    x,y,right,bottom = box
    bounds = face.getbbox(text,stroke_width=stroke)
    w,h = bounds[2]-bounds[0],bounds[3]-bounds[1]
    tile = Image.new("RGBA",(w,h))
    ImageDraw.Draw(tile).text((-bounds[0],-bounds[1]),text,font=face,fill=color,
                              stroke_width=stroke,stroke_fill=edge)
    scale = min((right-x)/w,(bottom-y)/h)
    tile = tile.resize((round(w*scale),round(h*scale)),Image.Resampling.LANCZOS)
    if center:
        x += (right-x-tile.width)//2
    y += (bottom-y-tile.height)//2
    im.paste(tile,(x,y),tile)


def panel(im, after, active, font):
    draw = ImageDraw.Draw(im)
    accent = "#f21670" if after else "#007ac5"
    if after:
        draw.rectangle((8,6,218,56),fill="black")
        caption(im,"Select Route",(10,9,211,49),font)
        bounds = (18,104,344,215)
        words = ["After","Love Story"]
        note = (430,197,895,257)
        lines = ["See what happens to each couple after","their romantic ending in the original game."]
    else:
        bounds = (602,8,939,195)
        words = ["Ultimate","Fighting","Summer Camp (UFN)"]
        note = (28,197,475,257)
        lines = ["What if, on your first summer break at","Shishiku, you joined a club's training camp?"]
    x,y,r,b = bounds
    draw.rectangle(bounds,fill="#121217")
    draw.line((x+8,y+14,x+9,b-10),fill=accent,width=6)
    height = (b-y-20)//len(words)
    for i,word in enumerate(words):
        top = y+10+i*height
        caption(im,word,(x+24,top,r-12,top+height-6),font,center=True)
    x,y,r,b = note
    draw.rectangle(note,fill="#37222d" if after else "#123b4e")
    for i,line in enumerate(lines):
        caption(im,line,(x+9,y+5+i*26,r-9,y+28+i*26),font)
    if not after:
        draw.rectangle((726,245,957,271),fill="black")
        caption(im,"D-Pad Select    O OK    X Back",(730,247,951,267),font)
    if not active:
        shade = Image.new("RGB",im.size,"black")
        for box in (bounds,note):
            im.paste(Image.blend(im.crop(box).convert("RGB"),shade.crop(box),0.43),box)


def route(blob, font):
    main = read(blob,16777216,1024,1024)
    after = main.crop((0,752,960,1024))
    off = main.crop((0,192,960,464))
    panel(after,True,True,font)
    panel(off,True,False,font)
    main.paste(after,(0,752))
    main.paste(off,(0,192))
    write(blob,16777216,main)
    ufn = read(blob,22538240,960,272)
    off_ufn = read(blob,21754880,960,272,True)
    panel(ufn,False,True,font)
    panel(off_ufn,False,False,font)
    write(blob,22538240,ufn)
    write(blob,21754880,off_ufn)
    view = Image.new("RGB",(960,544))
    view.paste(main.crop((0,472,960,744)),(0,0))
    view.paste(after,(0,0),after)
    view.paste(off_ufn,(0,272))
    return view


def characters(blob, font):
    large = read(blob,0,2048,2048)
    small = read(blob,16777216,512,512)
    d = ImageDraw.Draw(large)
    d.rectangle((10,230,320,333),fill="black")
    caption(large,"After",(19,234,180,271),font,"#fc1b70")
    caption(large,"Love Story",(22,278,309,324),font)
    d.rectangle((378,230,636,259),fill="black")
    caption(large,"Choose a character",(388,235,631,255),font)
    poses = [("Totomaru",1092,952,0,378),("Konparu",1092,400,1154,78),
             ("Kira",664,952,0,204),("Mirako",664,400,0,262),("Houoh",968,1504,0,320)]
    view = Image.new("RGB",(960,660),"#eccb6d")
    view.paste(large.crop((0,230,666,392)),(0,0))
    for i,(name,x,y,tx,ty) in enumerate(poses):
        box = (x+351,y+20,x+401,y+230)
        d.rectangle(box,fill="black")
        tile = Image.new("RGBA",(210,50),"black")
        caption(tile,name,(5,5,205,45),font,center=True)
        large.paste(tile.transpose(Image.Transpose.ROTATE_270),box)
        atlas = large if tx else small
        desc = (tx,ty,tx+(412 if name in ("Totomaru","Mirako") else 393),ty+50)
        atlas.paste((0,0,0,0),desc)
        caption(atlas,"After "+name+"'s romantic ending",(tx+3,ty+2,tx+385,ty+20),font,stroke=4)

        view.paste(large.crop(box),(i*75,170))
        view.paste(atlas.crop(desc),(420,170+i*65),atlas.crop(desc))
    small.paste((0,0,0,0),(195,166,436,196))
    caption(small,"D-Pad Select    O OK    X Back",(200,170,430,190),font,stroke=3)
    write(blob,0,large)
    write(blob,16777216,small)
    return view


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--write",action="store_true")
    args = parser.parse_args()
    data = dict(archive(PATH))
    font = next(o.read() for o in UnityPy.load(data[RESOURCES]).objects if o.type.name=="Font")
    font = ImageFont.truetype(BytesIO(bytes(font.m_FontData)),48)
    for (path,source),paint in zip(SOURCES.items(),[route,characters],strict=True):
        blob = bytearray((APP/path).read_bytes())
        check(sha(blob)==source,"Wrong route stream")
        size = len(blob)
        preview = paint(blob,font)
        check(size==len(blob),"Size changed")
        print(path,size,sha(blob))
        if args.write:
            (QA/path).parent.mkdir(parents=True,exist_ok=True)
            (QA/path).write_bytes(blob)
            preview.save(QA/(paint.__name__+".png"))


if __name__=="__main__":
    main()



