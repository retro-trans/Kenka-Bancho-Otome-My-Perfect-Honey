"""Localized video frames for PCSG01042. Copy the supplied AAC packets directly."""
import argparse
import json
import subprocess
from pathlib import Path
from io import BytesIO

import cv2
import numpy as np
from PIL import Image, ImageFont, ImageDraw
from scenario import APP, WORK, QA, sha, check, archive, PATH, UnityPy
from routes import caption
from repack import RESOURCES
from attack_text import notice
import credits

BASE=Path("Media/StreamingAssets")
SOURCES={BASE/f"{name}.mp4":digest for name,digest in {
    "attention":"60f5310d95129000d315f71f48d458250517e746e51e7292000daa12def8eb5b",
    "opening":"7f1c1b795b060d708b9b3db8c44da2566136345eb39b522e31bf3439d243876e",
    "ending_01_toto":"8d6f06e66414ebb698b801d36dd050a1dcf13b8d176208e670195e4e7086c520",
    "ending_02_kon":"265088642966c8f335c8bf56d4706af139d05db24e432f7e927b6b26622ca7dc",
    "ending_03_kira":"c44511a02c0b8d6cdb72334fd5fbae749434378fca85307706f932c71b2a9730",
    "ending_04_mira":"45ff57d78436ae7fd00257d76126b58ade956df79bc6554d8a7bc1c363b47aa6",
    "ending_05_houo":"d8a01b850818c98f1bc228c2d337982709208a221a5d15164cc4fae267be4bc5",
    "ending_06_UFN":"6a91e0b5d8a7eb619bb17c21856e366d38079459024f55914f8814688ca50aa0"
}.items()}
CACHE=WORK/"qa"/"movie-cache"
SOURCES[BASE/"Movies/KBO_#01.mp4"]="f9c4709ff2d27dcc6d5ccfc5ea88ee2ef2a37675b58f0c1330553eff1f3d9fcb"
def probe(path):
    return json.loads(subprocess.check_output(["ffprobe","-v","error","-show_streams","-of","json",path]))["streams"]

def sound_hash(path):
    return subprocess.check_output(["ffmpeg","-v","error","-i",path,"-map","0:a:0","-c","copy","-f","hash","-hash","sha256","-"])

def verify(source,out):
    source_streams=probe(source)
    dest_streams=probe(out)
    check(len(source_streams)==len(dest_streams)==2,"Unexpected track count")
    for i,(a,b) in enumerate(zip(source_streams,dest_streams)):
        fields=["codec_name","profile","time_base","nb_frames","start_time","duration_ts"]
        fields+=["width","height","level","pix_fmt","r_frame_rate","has_b_frames"] if i==0 else ["channels","sample_rate"]
        diff={k:(a[k],b[k]) for k in fields if a[k]!=b[k]}
        check(not diff,f"Track {i} {diff}")
    check(sound_hash(source)==sound_hash(out),"Audio mismatch")
    print("Verified",out.name,sha(out.read_bytes()),flush=True)

def title():
    logo=Image.open(QA/"logo.png")
    im=Image.new("RGBA",(960,544))
    logo=logo.resize((850,295),Image.Resampling.LANCZOS)
    im.alpha_composite(logo,(55,124))
    return np.array(im)[:,:,[2,1,0,3]]

def overlay(frame,tile,alpha=1):
    if alpha<=0:return
    y,x=np.nonzero(tile[:,:,3])
    a=(tile[y,x,3:4]*alpha).astype(np.int32)
    frame[y,x]=(tile[y,x,:3]*a+frame[y,x]*(255-a)+127)//255

def plate(lines,box,face):
    im=Image.new("RGBA",(960,544))
    ImageDraw.Draw(im).rounded_rectangle(box,12,fill=(22,16,24,255))
    x,y,r,b=box
    height=(b-y-20)//len(lines)
    for i,line in enumerate(lines):
        caption(im,line,(x+10,y+10+height*i,r-10,y+height*(i+1)+2),face,"white",center=True)
    return np.array(im)[:,:,[2,1,0,3]]

def opening():
    face=ImageFont.truetype("C:/Windows/Fonts/arialbd.ttf",62)
    logo=title()
    initial=plate(["KENKA BANCHO OTOME"],(93,205,867,331),face)
    song=plate(["TWO SOULS ~Toward a New Tomorrow~","Totomaru Minowa (KENN) & Takayuki Konparu (Shouta Aoi)",
                "Lyrics and music by Chiyomaru Shikura"],(119,159,841,381),face)
    def paint(frame,n):
        if 23<=n<90:
            overlay(frame,initial,min(1,(n-22)/8,(90-n)/8))
        elif 294<=n<431 or 2402<=n<2720:
            # The title settles over a textured pink field in both shots.
            y=53
            color=tuple(int(x) for x in np.median(frame[73:112,310:650],axis=(0,1)))
            cv2.rectangle(frame,(0,104),(959,440),color,-1)
            if n<431:
                alpha=min(1,(n-294)/6,(431-n)/5)
            else:
                alpha=min(1,(n-2402)/8,max(0,float(frame[y:110,310:650].mean()-16)/146))
            overlay(frame,logo,alpha)
        elif 1905<=n<1972:
            overlay(frame,song,min(1,(n-1905)/4,(1972-n)/4))
    return paint

def renderer(name):
    if name.startswith("ending"):
        roll=credits.make()
        return lambda f,n:credits.render(f,n,roll)
    if name=="opening":
        return opening()
    if name=="attention":
        font=next(o.read() for o in UnityPy.load(dict(archive(PATH))[RESOURCES]).objects if o.type.name=="Font")
        image=notice(ImageFont.truetype(BytesIO(bytes(font.m_FontData)),98))
        ref=np.array(image)[:,:,::-1]
        def paint(frame,n):
            scale=min(1,(n+1)/30,(240-n)/30)
            frame[:]=np.float32(ref)*scale
        return paint
    import episode
    return episode.renderer()

def build(rel):
    source=APP/rel
    check(sha(source.read_bytes())==SOURCES[rel],"Source mismatch")
    out=CACHE/rel
    out.parent.mkdir(parents=True,exist_ok=True)
    video=probe(source)[0]
    fps=video["r_frame_rate"]
    timescale=video["time_base"].split("/")[1]
    count=int(video["nb_frames"])
    change=renderer(rel.stem)
    cap=cv2.VideoCapture(str(source))
    cv2.setNumThreads(1)
    tmp=out.with_suffix(".tmp.mp4")
    args=["ffmpeg","-loglevel","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","960x544","-r",fps,
          "-i","pipe:0","-i",source,"-map","0:v:0","-map","1:a:0","-c:a","copy","-c:v","libx264",
          "-threads","5","-pix_fmt","yuv420p","-profile:v","high","-level:v",str(video["level"]),
          "-preset","fast","-crf","18","-maxrate","3400k","-bufsize","3400k","-g","60","-bf","2",
          "-x264-params","b-adapt=0:ref=2:open-gop=0","-video_track_timescale",timescale,
          "-avoid_negative_ts","make_non_negative","-use_editlist","0","-movflags","+faststart",tmp]
    process=subprocess.Popen(args,stdin=subprocess.PIPE)
    try:
        for n in range(count):
            ok,frame=cap.read()
            check(ok and frame.shape==(544,960,3),f"Bad frame {n}")
            change(frame,n)
            process.stdin.write(frame.tobytes())
            if n%1000==0:print(rel.stem,n,flush=True)
    finally:
        cap.release()
        process.stdin.close()
        check(process.wait()==0,"Encode failed")
    verify(source,tmp)
    tmp.replace(out)

def main():
    cli=argparse.ArgumentParser()
    cli.add_argument("names",nargs="*")
    cli.add_argument("--write",action="store_true")
    args=cli.parse_args()
    for rel in SOURCES:
        if args.names and rel.stem not in args.names:continue
        if args.write:
            import shutil
            verify(APP/rel,CACHE/rel)
            dest=QA/rel
            dest.parent.mkdir(parents=True,exist_ok=True)
            shutil.copyfile(CACHE/rel,dest)
        else:
            build(rel)

if __name__=="__main__":
    main()
