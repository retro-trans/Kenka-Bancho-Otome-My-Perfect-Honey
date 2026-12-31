"""Name entry form: background, scene layout and the Latin keyboard text.

The keyboard panel shows the lower part of the form itself, so it covers the kana keys underneath.
tools/name_patch.py keeps it open in Vita3K. Without that patch the kana keys and the three
character sets still work with four letters.
"""
import argparse
from io import BytesIO
from pathlib import Path
import struct
from PIL import Image, ImageDraw, ImageFont
from scenario import APP, QA, PATH, archive, UnityPy, check, sha
from repack import RESOURCES
from routes import read, write
import scene_types

ASSET = Path("Media/sharedassets9.assets.resS")
SOURCE = "a9630b2d8c0f34da17e4d67f80bb35bae8cd9018fc1554ad4a6c7c890130ceeb"
SCENE = "Media/level9"
PITCH = 44
COLUMNS = [-353+PITCH*i for i in range(14)]
ROWS = [46,-8,-61,-114,-168]
PANEL_TOP = 185


def wide(text):
    return "".join("\u3000" if c==" " else chr(ord(c)+0xFEE0) for c in text)


GRID = "\n".join([wide("ABCDEFGHIJKLM "),wide("NOPQRSTUVWXYZ "),wide("abcdefghijklm-"),
                  wide("nopqrstuvwxyz'"),wide("1234567890.!?")+"SP"])+"\n"
# Strings for the code patch: English default, original default, entry cursor and prompt
TAIL = 'Hinako\n\u3072\u306a\u3053\n_\nUse "\n" as your name?'


def face():
    env = UnityPy.load(dict(archive(PATH))[RESOURCES])
    font = next(o.read() for o in env.objects if o.type.name=="Font")
    return bytes(font.m_FontData)


def paint(im, data):
    ink = "#896532"
    pen = ImageDraw.Draw(im)
    def text(value, xy, size, color=ink, anchor="lm", target=None):
        (target or pen).text(xy,value,font=ImageFont.truetype(BytesIO(data),size),fill=color,anchor=anchor)
    def clear(box, dy):
        """Cover a label with the clean paper directly above or below it."""
        x,y,right,bottom = box
        im.paste(im.crop((x,y+dy,right,bottom+dy)),(x,y))
    clear((300,48,535,79),-26)
    clear((155,73,220,93),-20)
    clear((160,103,185,121),35)
    clear((370,103,395,121),35)
    for box in [(194,498,250,527),(309,498,365,527),(427,498,497,527),(558,498,612,527),(640,498,796,527)]:
        clear(box,-28)
    pen.polygon([(0,0),(104,0),(128,27),(111,108),(0,114)],fill="#feac9c")
    tab = Image.new("RGBA",(190,190))
    text("Name Entry",(95,95),21,"#232323","mm",ImageDraw.Draw(tab))
    tab = tab.rotate(43,resample=Image.Resampling.BICUBIC)
    im.paste(tab,(60-95,60-95),tab)
    text("Application for Admission",(418,62),23,anchor="mm")
    text("Full Name",(164,84),13)
    text("Family",(163,112),11)
    text("Given",(374,112),11)
    # Thirteen even columns have no divider
    im.paste(im.crop((380,200,386,467)),(387,200))
    pen.rectangle((788,233,884,327),fill="#c5141f")
    for line,y in [("KOTOBUKI",250),("GIRLS'",280),("HIGH",310)]:
        text(line,(836,y),15,"white","mm")
    for value,x in [("Select",196),("Confirm",311),("Reset",428),("Back",560),("START  Accept Name",642)]:
        text(value,(x,513),16)


def scene(source):
    env = UnityPy.load(source[SCENE])
    objects = {o.path_id:o for o in env.objects}
    changed = {}
    def raw(index, kind, size=None):
        check(objects[index].type.name==kind,"Unexpected object "+str(index))
        data = bytearray(changed.get(index,objects[index].get_raw_data()))
        check(size is None or len(data)==size,"Unexpected size "+str(index))
        return data
    def place(index, x, y, width, height):
        data = raw(index,"RectTransform")
        struct.pack_into("<2f",data,28,x,y)
        struct.pack_into("<4f",data,len(data)-24,x,y,width,height)
        changed[index] = bytes(data)
    def label(index, value=None, size=None, alignment=None, fit=None, color=None, spacing=None):
        data = raw(index,"MonoBehaviour")
        check(struct.unpack_from("<iq",data,196)==(5,4),"Unexpected label font")
        if size:
            struct.pack_into("<i",data,208,size)
        if fit:
            struct.pack_into("<3i",data,216,1,*fit)
        if alignment is not None:
            struct.pack_into("<i",data,228,alignment)
        if spacing:
            struct.pack_into("<f",data,248,spacing)
        if color:
            data[44:60] = color
        if value is not None:
            value = value.encode()
            data[252:] = struct.pack("<i",len(value))+value.ljust((len(value)+3)//4*4,b"\0")
        changed[index] = bytes(data)
    # Family name in one piece
    label(234,"Nakayama",30,4)
    label(233,"")
    label(229,"")
    place(161,12,5,200,60)
    # The first slot holds the whole name in the patched game and shrinks to the box
    for i,(text,rect,bar) in enumerate([(212,144,172),(188,121,179),(205,137,181),(230,156,177)]):
        label(text,"",32,3,(20,32) if i==0 else None)
        width = 280 if i==0 else 160
        place(rect,385+PITCH*i+width/2-509,5,width,48)
        place(bar,-49+PITCH*i,0,100,100)
    for index in (1,50,62,52):
        data = raw(index,"GameObject")
        check(data[-1]==1,"Unexpected object state")
        data[-1] = 0
        changed[index] = bytes(data)
    # Keyboard panel: the form art from PANEL_TOP down
    place(175,0,0,960,544)
    place(169,0,0,100,100)
    data = raw(251,"MonoBehaviour",236)
    check(struct.unpack_from("<iq2i",data,196)==(4,6,0,0),"Unexpected panel image")
    struct.pack_into("<iqi",data,196,4,5,3)
    struct.pack_into("<if",data,220,1,(544-PANEL_TOP)/544)
    changed[251] = bytes(data)
    place(134,-15,-87,720,300)
    label(202,GRID+TAIL,40,color=raw(193,"MonoBehaviour",272)[44:60],spacing=0.664)
    # The letter spacing component adds a percentage of the font size: 40 + 10% = one column
    data = raw(201,"MonoBehaviour",40)
    check(struct.unpack_from("<f",data,36)==(29,),"Unexpected letter spacing")
    struct.pack_into("<f",data,36,10)
    changed[201] = bytes(data)
    # Brush cursor
    place(151,COLUMNS[0],ROWS[0],80,48)
    data = raw(223,"MonoBehaviour",236)
    check(struct.unpack_from("<iq",data,196)==(4,8),"Unexpected cursor image")
    struct.pack_into("<iq",data,196,4,7)
    changed[223] = bytes(data)
    data = raw(221,"MonoBehaviour",140)
    check(struct.unpack_from("<i",data,32)[0]==13 and struct.unpack_from("<i",data,88)[0]==5,"Unexpected cursor stops")
    struct.pack_into("<13i",data,36,*COLUMNS[:13])
    struct.pack_into("<5i",data,92,*ROWS)
    changed[221] = bytes(data)
    for index,data in changed.items():
        objects[index].set_raw_data(data)
    out = scene_types.restore(source[SCENE],env.file.save())
    check({o.path_id:o.get_raw_data() for o in UnityPy.load(out).objects}==
          {i:changed[i] if i in changed else o.get_raw_data() for i,o in
           {o.path_id:o for o in UnityPy.load(source[SCENE]).objects}.items()},"Name scene readback failed")
    return {SCENE:out}


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--write",action="store_true")
    args = cli.parse_args()
    data = bytearray((APP/ASSET).read_bytes())
    check(sha(data)==SOURCE,"Wrong name image")
    im = read(data,74816,960,544)
    paint(im,face())
    write(data,74816,im)
    check(len(data)==2163776,"Wrong stream length")
    print(ASSET,sha(data))
    if args.write:
        (QA/ASSET).parent.mkdir(parents=True,exist_ok=True)
        (QA/ASSET).write_bytes(data)
        im.save(QA/"name-entry.png")


if __name__=="__main__":
    main()
