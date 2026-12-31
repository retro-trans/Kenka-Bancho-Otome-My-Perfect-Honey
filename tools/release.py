"""Pack the current build as a public release. Every patch needs the player's own copy of the game.
usage: release.py inventory RETRO_TRANS_TOOLS PKG LICENCE   once: size and SHA-256 of every file of a clean installation (work/source/inventory.json)
       release.py pack RETRO_TRANS_TOOLS                    after patch_game.py; output in work/output/release-<version>
       release.py test RETRO_TRANS_TOOLS PKG LICENCE [ZIP|live]   build the English PKG with Retro Trans and check it (work/output/release-test)
       release.py finish RETRO_TRANS_TOOLS   after test and commit: README, licences, validation record and checksums"""
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
from zipfile import ZipFile, ZipInfo, ZIP_DEFLATED
from scenario import APP, BUILD, WORK, check
from patch_game import FILES
import name_patch

TITLE = "PCSG01042"
CONTENT = "JP0365-PCSG01042_00-0000000000000000"
NAME = "Kenka Bancho Otome: My Perfect Honey"
REPO = "https://github.com/retro-trans/Kenka-Bancho-Otome-My-Perfect-Honey"
SHORT = f"Kenka-Bancho-Otome-My-Perfect-Honey-English-v{BUILD}"
PKG = dict(bytes=1707004384,sha256="667e84fa2775075790e830cb0d752ae8cf9febb3e85640dfae4c1bcb1c35434a")
INVENTORY = WORK/"source"/"inventory.json"
OUT = WORK/"output"/f"release-{BUILD}"
# Retro Trans takes at most 64 MiB of Vita patches. The six ending rolls and the bonus episode ship as a separate pack.
MOVIES = [f for f in FILES if f.suffix==".mp4" and (f.name.startswith("ending_") or f.parent.name=="Movies")]
MOVIE_CMD = r"""@echo off
setlocal
cd /d "%~dp0"
set "APP=%~1"
if not exist xdelta3.exe (
  echo Put xdelta3.exe in this folder first. See README.txt.
  goto end
)
if not exist "%APP%\Media\StreamingAssets\Movies" (
  echo Drag the installed game folder PCSG01042 onto this file. See README.txt.
  goto end
)
set BAD=0
@CALLS@
if %BAD%==0 (echo All @COUNT@ movies are in English now.) else (echo %BAD% of @COUNT@ movies were not changed. They may be English already.)
goto end

:movie
.\xdelta3.exe -f -d -s "%APP%\%~1" "%~1.xdelta" "%APP%\%~1.new" 2>nul
if errorlevel 1 (
  if exist "%APP%\%~1.new" del "%APP%\%~1.new"
  echo Not changed: %~1
  set /a BAD+=1
  exit /b
)
move /y "%APP%\%~1.new" "%APP%\%~1" >nul
echo Done: %~1
exit /b

:end
if "%~2"=="" pause
"""
MOVIE_README = f"""{NAME} English v{BUILD}: movie pack

English credits for the six endings and English subtitles for the bonus episode.
Install the English game first. These seven movies are too large for Retro Trans.

WINDOWS
1. Close the game. Unzip this pack into a new folder.
2. Get xdelta3 for Windows from https://github.com/jmacd/xdelta-gpl/releases, rename the program to xdelta3.exe and put it next to Patch-Movies.cmd.
3. In your Vita3K data folder, open ux0/app and drag the folder {TITLE} onto Patch-Movies.cmd.
Each movie is replaced only if the result is correct. To undo it, install the game again.

OTHER SYSTEMS
Run this for each of the seven files, then replace the original with the output:
   xdelta3 -d -s original.mp4 original.mp4.xdelta output.mp4
"""
ENTRY_README = f"""{NAME} English v{BUILD}: name entry for Vita3K

This file gives the name screen one English keyboard and names of up to 12 characters.
It also puts the default name and the time of day in new saves in English.
The game works without it: names then have up to four characters.

1. Copy {name_patch.NAME} to the folder "cheats" in the Vita3K data folder. Create the folder if it is missing.
2. In Vita3K, open Manage > Cheats and check that "Enable cheats" and "English name entry" are on.
3. Restart the game.

It needs a Vita3K build with the Cheats menu (December 2026 or later).
Do not use it with a cheat plugin on a real Vita. Its addresses only fit Vita3K.
"""
CREDITS = f"""{NAME} - English translation {BUILD}

Project lead: pow
Translation and tools: made with Claude (Anthropic), directed by pow
Project: {REPO}
Discord: https://discord.gg/nZBZfTDfCP

This patch is free. Do not sell it. The translation is under CC BY-NC 4.0 (https://creativecommons.org/licenses/by-nc/4.0/).
It is an unofficial fan translation. The game belongs to Spike Chunsoft.
"""


def ident(path):
    digest = hashlib.sha256()
    with open(path,"rb") as source:
        while block := source.read(1<<22):
            digest.update(block)
    return dict(bytes=os.path.getsize(path),sha256=digest.hexdigest())


def pack_zip(path, rows):
    with ZipFile(path,"x",ZIP_DEFLATED,compresslevel=6) as archive:
        for name, data in rows:
            info = ZipInfo(name,(2026,1,1,0,0,0))
            info.compress_type = ZIP_DEFLATED
            info.external_attr = 0o100644<<16
            archive.writestr(info,data)


def delta_path(rel):
    return WORK/"qa"/BUILD/"delta"/rel.with_suffix(rel.suffix+".xdelta")


def windows(text):
    return text.replace("\n","\r\n").encode("ascii")


def inventory(pkg, licence):
    from retro_trans import core, vita_pkg
    from retro_trans.vita_downloads import VitaReleaseClient
    cache = core.cache_directory()
    with vita_pkg.decrypted_source(Path(pkg),Path(licence),WORK/"output"/"inventory.pkg",VitaReleaseClient(cache=cache),cache,
                                   None,None,title_id=TITLE,workspace=True,package_identity=PKG) as space:
        source = space["source"]
        rows = [dict(path=f.relative_to(source).as_posix(),**ident(f)) for f in sorted(source.rglob("*")) if f.is_file()]
    INVENTORY.write_text(json.dumps(rows,indent=1))
    print(len(rows),"files")


def pack():
    from retro_trans import vita_translation
    sources = {r["path"]:dict(bytes=r["bytes"],sha256=r["sha256"]) for r in json.loads(INVENTORY.read_text())}
    qa = WORK/"qa"/BUILD
    OUT.mkdir()
    rows, deltas = [], []
    for rel in FILES:
        path = rel.as_posix()
        check(ident(APP/rel)==sources[path],"Not the original "+path)
        if rel in MOVIES:
            continue
        delta = delta_path(rel)
        name = "VITA-"+path.replace("/","-")+".xdelta"
        deltas.append((name,delta.read_bytes()))
        rows.append(dict(path=path,source=sources[path],target=ident(qa/"verified"/rel),patch=dict(name=name,**ident(delta))))
    note = CREDITS.encode()
    extra = dict(path="CREDITS/README.txt",name="CREDITS-README.txt",bytes=len(note),sha256=hashlib.sha256(note).hexdigest())
    data = vita_translation.validate(dict(schema=vita_translation.SCHEMA,name=NAME+" - English",build=BUILD,title_id=TITLE,
        content_id=CONTENT,target="Vita3K",minimum_app_version="0.5.24",engine="pfs-v5-pkg-key2",package=PKG,
        source_files=[dict(path=k,**v) for k,v in sources.items()],files=rows,extras=[extra]))
    raw = (json.dumps(data,indent=1)+"\n").encode()
    (OUT/"VITA-PKG.json").write_bytes(raw)
    target = OUT/f"{SHORT}-Vita-PKG-patches.zip"
    pack_zip(target,[("VITA-PKG.json",raw),*deltas,(extra["name"],note)])
    with vita_translation.archive_description(target):
        pass
    calls = "\n".join('call :movie "'+str(rel)+'"' for rel in MOVIES)
    command = MOVIE_CMD.replace("@CALLS@",calls).replace("@COUNT@",str(len(MOVIES)))
    pack_zip(OUT/f"{SHORT}-movie-pack.zip",[("README.txt",windows(MOVIE_README)),("Patch-Movies.cmd",windows(command)),
                                            *((rel.as_posix()+".xdelta",delta_path(rel).read_bytes()) for rel in MOVIES)])
    pack_zip(OUT/f"{SHORT}-name-entry.zip",[("README.txt",windows(ENTRY_README)),(name_patch.NAME,name_patch.render().encode("ascii"))])
    shutil.copyfile(WORK/"output"/f"{TITLE}-{BUILD}.zip",OUT/f"{SHORT}-file-patches.zip")
    for path in sorted(OUT.iterdir()):
        print(path.stat().st_size,ident(path)["sha256"],path.name)


def test(pkg, licence, patch=None):
    from retro_trans import vita_translation
    from retro_trans.vita_downloads import VitaReleaseClient
    from retro_trans.core import cache_directory
    folder = WORK/"output"/"release-test"
    folder.mkdir(exist_ok=True)
    target = folder/f"{SHORT}.pkg"
    live = patch=="live"
    patch = None if live else patch or OUT/f"{SHORT}-Vita-PKG-patches.zip"
    seen = []
    def progress(message, fraction=None):
        if message not in seen:
            seen.append(message)
            print(message,flush=True)
    client = VitaReleaseClient(cache=cache_directory())
    vita_translation.apply(Path(pkg),Path(licence),target,patch,client,None,None,progress)
    print(target.with_suffix(".validation.json").read_text())


def finish():
    from retro_trans import __version__
    root = WORK.parent
    git = lambda *a: subprocess.run(["git","-C",str(root),*a],capture_output=True,text=True,check=True).stdout.strip()
    check(not git("status","--porcelain"),"Commit first")
    profile = json.loads((OUT/"VITA-PKG.json").read_text())
    result = json.loads((WORK/"output"/"release-test"/f"{SHORT}.validation.json").read_text())
    check(result["native_pkg_install_verified"] and result["version"]==BUILD,"Run the test first")
    sources = {r["path"]:r for r in json.loads(INVENTORY.read_text())}
    rows = [(rel.as_posix(),sources[rel.as_posix()],ident(WORK/"qa"/BUILD/"verified"/rel),rel in MOVIES) for rel in FILES]
    sums = "\n".join(f"{path}{'  (movie pack)' if movie else ''}\n   original  {a['bytes']:,} bytes, SHA-256 {a['sha256']}\n"
                     f"   English   {b['bytes']:,} bytes, SHA-256 {b['sha256']}" for path,a,b,movie in rows)
    (OUT/f"README-v{BUILD}.txt").write_text(f"""{NAME}, English v{BUILD}
PlayStation Vita, Japan, {TITLE} version 01.02 (app version 01.00)

YOU NEED
Your own copy of the game as the original Japanese PKG, and its matching licence (work.bin or .rif).
   Size     {PKG['bytes']:,} bytes
   SHA-256  {PKG['sha256']}
The licence is never uploaded and is not included. How to get it:
https://github.com/retro-trans/retro-trans-tools/blob/main/docs/VITA_WORK_BIN.md (use the folder {TITLE})

VITA3K, WITH RETRO TRANS (WINDOWS)
1. Get Retro Trans: https://github.com/retro-trans/retro-trans-tools/releases/latest
2. Open Automatic and click Refresh catalog.
3. Select the PKG and the licence, choose a new file name and click Patch. Keep 10 GB free.
4. In Vita3K, choose File > Install .pkg and select the English PKG and the same licence.
5. For the English keyboard, install {SHORT}-name-entry.zip. Its README has the steps.
6. For English ending credits and bonus episode subtitles, install {SHORT}-movie-pack.zip. Its README has the steps.
To use a downloaded patch, select {SHORT}-Vita-PKG-patches.zip under Local patch on the Vita tab.

BY HAND, WITH XDELTA3
{SHORT}-file-patches.zip has one patch for each of the {len(FILES)} changed files of a decrypted copy, and the name entry file.
   xdelta3 -d -s original patch.xdelta output

REAL VITA
Never tested on a console. Do not use the name entry file there.

SAVES
Keep a copy first. Saves made in the Japanese version have not been tested.

CHECKSUMS OF THE CHANGED FILES
{sums}

HELP AND FEEDBACK
Discord: https://discord.gg/nZBZfTDfCP
Project: {REPO}

This patch is free. Do not sell it. License terms are in LICENSES-v{BUILD}.txt.
""",encoding="utf8",newline="\n")
    parts = [(root/n).read_text(encoding="utf8") for n in ("LICENSE.md","LICENSE-TOOLS.md","LICENSE-TEXT.txt")]
    (OUT/f"LICENSES-v{BUILD}.txt").write_text(("\n\n"+"="*78+"\n\n").join(parts),encoding="utf8",newline="\n")
    played = json.loads((WORK/"output"/"release-test"/"played.json").read_text())
    (OUT/"VITA-VALIDATION.json").write_text(json.dumps(dict(schema=1,version=BUILD,title_id=TITLE,content_id=CONTENT,source_commit=git("rev-parse","HEAD"),
        source_package=PKG,retro_trans=dict(minimum_app_version="0.5.24",tested_version=__version__,route="local patch ZIP, before publication"),
        vita3k=dict(components=len(profile["files"]),native_pkg_install_verified=True,verified_game_files=result["verified_files"],
                    movie_pack_files=len(MOVIES),**played),
        console=dict(tested_on_console=False)),indent=1)+"\n")
    names = sorted(p.name for p in OUT.iterdir() if p.name!="SHA256SUMS.txt")
    (OUT/"SHA256SUMS.txt").write_text("".join(f"{ident(OUT/n)['sha256']}  {n}\n" for n in names),newline="\n")
    print("\n".join(names))


if __name__=="__main__":
    sys.path.insert(0,os.path.abspath(sys.argv[2]))
    dict(inventory=inventory,pack=pack,test=test,finish=finish)[sys.argv[1]](*sys.argv[3:])
