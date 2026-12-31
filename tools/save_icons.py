"""Update the nine save slot thumbnails, using the translated title artwork."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from scenario import APP, QA, WORK, check, sha
from routes import caption

FOLDER = Path("Media/StreamingAssets")
SOURCES = {FOLDER / f"{name}.png": digest for name, digest in {
    "all_save": "d2dcd84038be14c37643b2378f3f02753c68b9a6361ea313ff917230b4d03319",
    "new_save": "1444c9211b233a769b03f02b015da744829cf85919e2df91bca1d93a1a9d867c",
    "saveload_sam_hina": "12b8584eb6d0cf408013a8538412602cbd4ad4ce68492186a26b4e8f98e2c9d3",
    "saveload_sam_hou": "69e282fa8f60f38bb56788b873fc0c49143353a6b78ce41e14438d094c887801",
    "saveload_sam_kira": "83851e29235557ce38cd64c4945896b7a6319751f75c716535f4277ef9e1861e",
    "saveload_sam_kon": "f67a14d1c0ba83449dd36e3003f33c5736da064eafa847cc0e9678ebd2083ed1",
    "saveload_sam_mira": "af877530504f2659f1024d46a48109bf5bacf04f784aeec3e19cc353e88d92af",
    "saveload_sam_new": "ed753ca80db0fccd79af3582975e5c90f854b77d66f3503cfe98fd3443760b4d",
    "saveload_sam_toto": "08a820a4d71e9fbd4e21fe15ded4d403eac2bd0aa0403f6f6345885972da6857"
}.items()}

def main():
    logo = Image.open(QA/"logo.png")
    font = ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",48)
    sheet = Image.new("RGB",(972,552),"#777777")
    for i,(rel,digest) in enumerate(SOURCES.items()):
        source = APP / rel
        check(sha(source.read_bytes()) == digest, "Unexpected thumbnail")
        original = Image.open(source)
        im = original.convert("RGBA")
        w,h = im.size
        new = "new" in rel.stem
        x,y,r,b = (9,19,151,68) if i==1 else (14,8,148,53) if new else (71,24,158,57) if i==0 else (47,3,160,43)
        draw = ImageDraw.Draw(im)
        draw.rounded_rectangle((x,y,r,b),4,fill="#fff2db")
        tile = logo.resize((r-x-4,b-y-2),Image.Resampling.LANCZOS)
        im.alpha_composite(tile,(x+2,y+1))
        if i<2:
            box = (43,70,117,83) if new else (86,63,146,75)
            draw.rounded_rectangle(box,3,fill="#fff2db")
            caption(im,"NEW DATA" if new else "SAVE DATA",box,font,"black",center=True)
        out = QA / rel
        out.parent.mkdir(parents=True,exist_ok=True)
        im.convert(original.mode).save(out)
        restored = Image.open(out)
        check(restored.size == (w,h) and restored.mode == original.mode,"Changed thumbnail format")
        sheet.paste(im.resize((324,184)),(324*(i%3),184*(i//3)))
    sheet.save(WORK/"qa"/"save-en.png")

if __name__ == "__main__":
    main()
