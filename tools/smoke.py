"""Replay the recorded UFN route on a fresh copy of the verified patch."""
from datetime import datetime, timezone
import json
import argparse
import os
from pathlib import Path
import shutil
import socket
import sys
import tempfile
import time

from scenario import APP, BUILD, QA, WORK, check, sha
from patch_game import FILES

root = WORK / "emulator/vita3k-headless"
sys.path.insert(0, str(root))
from vita3k_states import clone
from vita3k_headless import Vita3K

route = [
    150, "CROSS", 165, "START", 160, "CIRCLE", 180, "START", 40,
    "LEFT", 20, "CIRCLE", 350, "DOWN", 30, "CIRCLE", 35, "LEFT", 20,
    "CIRCLE", 360, 60, 60, 60, 60, 80, "CIRCLE", 65, "CIRCLE", 140, "CIRCLE", 110, "CIRCLE", 140, "CIRCLE", 180, "CIRCLE", 180, "CIRCLE", 110, "CIRCLE", 200
]


def main():
    cli = argparse.ArgumentParser()
    cli.add_argument("--after",action="store_true")
    cli.add_argument("--options",action="store_true")
    cli.add_argument("--extras",action="store_true")
    cli.add_argument("--names",action="store_true")
    cli.add_argument("--custom",action="store_true")
    cli.add_argument("--bonus",action="store_true")
    cli.add_argument("--opening",action="store_true")
    cli.add_argument("--replay",action="store_true")
    cli.add_argument("--gallery",action="store_true")
    cli.add_argument("--probe",help="Temporary UFN opening redirect for testing")
    cli.add_argument("--menu",action="store_true",help="Inspect the dialogue controls and save/load prompts")
    args = cli.parse_args()
    actions = route[:13]+["CIRCLE",270,"RIGHT",120,"CIRCLE",120,"LEFT",30,"CIRCLE",650,"CIRCLE",100,"CIRCLE",140,"CIRCLE",140] if args.after else route
    if args.options:
        actions = route[:5]+["DOWN",30,"DOWN",30,"DOWN",30,"CIRCLE",230,"R",90,"R",90]
    if args.extras:
        actions = route[:5]+["DOWN",30,"DOWN",30,"CIRCLE",220,"DOWN",60,"CIRCLE",200]
    if args.gallery:
        actions = route[:5]+["DOWN",30,"DOWN",30,"CIRCLE",220,"CIRCLE",200,"R",70,"R",70,"R",70,"R",70,"R",70]
    if args.replay:
        actions = route[:5]+["DOWN",30,"DOWN",30,"CIRCLE",220,"DOWN",40,"DOWN",40,"DOWN",40,"CIRCLE",200,"R",70,"R",70,"R",70,"R",70,"R",70]
    if args.names:
        actions = route[:7]+["DOWN",30,"DOWN",30]+["RIGHT",20]*10+["CIRCLE",100,"CIRCLE",60,"CIRCLE",60]
    if args.custom:
        actions = route[:7]+["CROSS",20]*3+["DOWN",30,"DOWN",30]+["RIGHT",20]*10
        actions += ["CIRCLE",70,"CIRCLE",70,"START",60]+route[9:30]
    if args.bonus:
        actions = route[:5]+["UP",50,"CIRCLE",230,"CIRCLE",180,"CIRCLE",180,"SELECT",90,180,180,
                             "CIRCLE",60,"CIRCLE",180,"TRIANGLE",120,"CROSS",180]
    if args.opening:
        actions = [120,180,330,180,"CROSS",180,"START",160]
    if args.menu:
        actions = route[:21]+[200,"L",75,"LEFT",50,"CIRCLE",180,"CIRCLE",150,"R",75,"LEFT",50,"CIRCLE",180]
    if args.probe:
        actions = route[:21]+[240]+["CIRCLE",90]*34
        if args.custom:
            actions = route[:7]+["CROSS",20]*3+["DOWN",30,"DOWN",30]+["RIGHT",20]*10
            actions += ["CIRCLE",70,"CIRCLE",70,"START",60]+route[9:21]+[240,"CIRCLE",120]
        if args.probe=="kboTEXT_50ufn_13_03":
            actions = route[:21]+[240]+["CIRCLE",100]*30
        elif args.probe=="kboTEXT_01toto_31":
            actions = route[:21]+[220,"CIRCLE",100,"CIRCLE",180,160,180,180,"CROSS",160]
        elif args.probe=="kboTEXT_50ufn_09_01":
            actions = route[:21]+[240]+["CIRCLE",100]*12+[120]*10
        elif args.probe=="kboTEXT_50ufn_01":
            actions=route[:21]+[180,"CIRCLE",150,"CIRCLE",150,"DOWN",120]
    os.environ["SDL_JOYSTICK_DIRECTINPUT"] = "0"
    out = WORK/"ui"/(BUILD+("-probe-" if args.probe else "-gallery-" if args.gallery else "-replay-" if args.replay else "-names-" if args.names else "-extras-" if args.extras else "-options-" if args.options else "-after-" if args.after else "-ufn-")+datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ"))
    out.mkdir()
    print(out,flush=True)
    with tempfile.TemporaryDirectory(dir=root.parent,prefix="vita3k-preview-") as tmp:
        exe = clone(root/"Vita3K.exe","PCSG01042",Path(tmp)/"runtime")
        for rel,expected in FILES.items():
            check(sha((APP/rel).read_bytes())==expected,"Wrong base")
            dest = exe.parent/APP.relative_to(root)/rel
            shutil.copyfile(QA/"verified"/rel,dest)
        if args.probe:
            from scene_probe import redirect
            redirect(exe.parent/APP.relative_to(root)/"archive.psarc",args.probe)
        with socket.socket() as sock:
            sock.bind(("127.0.0.1",0))
            client = Vita3K(sock.getsockname()[1],timeout=20)
        proc = client.start("PCSG01042",exe,timeout=120)
        try:
            deadline = time.monotonic()+120
            while "Opening file: app0:/Media/StreamingAssets/opening.mp4" not in (exe.parent/"portable/vita3k.log").read_text(encoding="utf8",errors="replace"):
                check(proc.poll() is None and time.monotonic()<deadline,"Opening movie did not start")
                time.sleep(0.25)
            with (out/"session.jsonl").open("w") as log:
                from PIL import Image
                selected = False
                for i,action in enumerate(actions):
                    if isinstance(action,int):
                        client.wait_frames(action)
                    else:
                        client.press(action,ms=85 if (args.names or args.custom) and i>=7 else 220)
                    client.screenshot(out/f"{i:02d}.png")
                    print(json.dumps(dict(step=i,action=action,status=client.status())),file=log,flush=True)
                    if args.probe=="kboTEXT_50ufn_09_01" and not selected:
                        with Image.open(out/f"{i:02d}.png") as frame:
                            hit = frame.getpixel((279,167))[:3]==(255,51,151)
                        if hit:
                            actions[i+1:] = ["CIRCLE",100,"CIRCLE",180,120,120,"UP",50,"CIRCLE",90,"CIRCLE",90,"CIRCLE",90]+[30]*12
                            selected = True
                    if args.probe=="kboTEXT_50ufn_13_03" and not selected:
                        with Image.open(out/f"{i:02d}.png") as frame:
                            hit = frame.getpixel((279,167))[:3]==(255,51,151)
                        if hit:
                            actions[i+1:] = ["DOWN",75,"DOWN",75,"CIRCLE",180,"DOWN",120]
                            selected = True
                if args.probe=="kboTEXT_50ufn_13_03":
                    check(selected,"Choice screen not reached")
        finally:
            if proc.poll() is None:
                client.stop()
                proc.wait(timeout=30)
            shutil.copyfile(exe.parent/"portable/vita3k.log",out/"vita3k.log")


if __name__=="__main__":
    main()
















