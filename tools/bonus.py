"""Bonus anime synopsis, episode title and controller legend."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from scenario import APP, QA, WORK, check, sha
from routes import caption, read, write

ASSET=Path("Media/sharedassets17.assets.resS")
SOURCE="fc199a26dd8c035b22acc1e09b10a4e4b57614dcd1941b74be35a80a00faca51"
LINES=[
    "Kenka Bancho Otome - Girl Beats Boys",
    "#1   One Shot, One Encounter",
    "On her way to her high school entrance ceremony,",
    "Hinako Nakayama ends up at Shishiku Academy,",
    "the prefecture's most notorious school for delinquents.",
    "She's stunned to find the boys in a full-blown brawl.",
    '“This is Shishiku’s entrance ceremony!”',
    "Just as she's about to get caught up in the fight,",
    "a boy named Totomaru Minowa appears."
]

def main():
    source=bytearray((APP/ASSET).read_bytes())
    check(sha(source)==SOURCE,"Unexpected bonus page")
    im=read(source,312064,960,544,True)
    pen=ImageDraw.Draw(im)
    bold=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",60)
    body=ImageFont.truetype("C:/Windows/Fonts/arial.ttf",60)
    pen.polygon([(0,0),(108,0),(123,26),(111,109),(25,116),(0,86)],fill="#feb1d0")
    for word,top in [("Bonus",19),("Video",59)]:
        caption(im,word,(2,top,113,top+36),bold,"#4d391a",center=True)
    for i,line in enumerate(LINES):
        y=106+round(41.5*i)
        pen.rectangle((486,y,922,y+37),fill="#faf5ec")
        caption(im,line,(490,y+4,918,y+34),bold if i<2 else body,"#222021")
    pen.rectangle((85,353,430,485),fill="#f7ede4")
    caption(im,"KENKA BANCHO OTOME",(92,367,423,420),bold,"#171219",center=True)
    caption(im,"GIRL BEATS BOYS",(100,430,415,469),bold,"#c30843",center=True)
    pen.rectangle((374,490,585,532),fill="#f7ede4")
    for word,x,r in [("O Play",385,467),("X Back",495,573)]:
        caption(im,word,(x,499,r,524),bold,"#906125",center=True)
    write(source,312064,im)
    check(len(source)==(APP/ASSET).stat().st_size,"Wrong stream length")
    (QA/ASSET).parent.mkdir(parents=True,exist_ok=True)
    (QA/ASSET).write_bytes(source)
    im.save(WORK/"qa"/"bonus-en.png")

if __name__=="__main__":
    main()
