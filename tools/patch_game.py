from pathlib import Path
import argparse
import shutil
import subprocess
from zipfile import ZipFile, ZIP_DEFLATED
from scenario import APP, BUILD, SOURCE, WORK, check, sha
from title import SFO_HASH
import menu
import routes
import managed
import name_entry
import name_patch
import date_cards
import options
import extras
import gallery
import battle_ui
import save_icons
import bonus
import movies

FILES = {Path("archive.psarc"):SOURCE, Path("sce_sys/param.sfo"):SFO_HASH, menu.ATLAS:menu.SOURCE, **routes.SOURCES, managed.ASSET:managed.SOURCE, name_entry.ASSET:name_entry.SOURCE, date_cards.ASSET:date_cards.SOURCE, options.ASSET:options.SOURCE, **extras.SOURCES, gallery.ASSET:gallery.SOURCE}


FILES.update(battle_ui.SOURCES)
FILES.update(save_icons.SOURCES)
FILES[bonus.ASSET] = bonus.SOURCE
FILES.update(movies.SOURCES)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--reuse", help="Reuse matching deltas from a verified local build")
    args = parser.parse_args()
    qa = WORK/"qa"/BUILD
    previous = None
    if args.reuse:
        check(args.reuse.startswith("0.1.") and args.reuse[4:].isdigit() and args.reuse!=BUILD,"Invalid prior build")
        previous = WORK/"qa"/args.reuse
    target = WORK/"output"/f"PCSG01042-{BUILD}.zip"
    tool = Path("D:/Games/xdelta.exe")
    manifest = []
    for rel, expected in FILES.items():
        source = APP/rel
        check(sha(source.read_bytes())==expected,"Wrong source "+str(rel))
        built_path = qa/rel if rel.name!="param.sfo" else qa/"title-preview.sfo"
        delta = qa/"delta"/rel.with_suffix(rel.suffix+".xdelta")
        dest = qa/"verified"/rel
        for path in [delta,dest]:
            path.parent.mkdir(parents=True,exist_ok=True)
        built = built_path.read_bytes()
        if previous and (previous/"verified"/rel).is_file() and (previous/"verified"/rel).read_bytes()==built:
            shutil.copyfile(previous/"delta"/delta.relative_to(qa/"delta"),delta)
        else:
            subprocess.run([tool,"-f","-e","-s",source,built_path,delta],check=True)
        subprocess.run([tool,"-f","-d","-s",source,delta,dest],check=True)
        check(dest.read_bytes()==built,"Patch mismatch "+str(rel))
        print(rel,delta.stat().st_size,sha(built))
        manifest.append(f"{rel.as_posix()}  {expected}  {sha(built)}")
    with ZipFile(target,"w",compression=ZIP_DEFLATED) as archive:
        guide = f"""PCSG01042 {BUILD} English patch
Kenka Bancho Otome - My Perfect Honey

Use the decrypted Japanese VERSION 01.02, APP_VER 01.00 base files.
Apply all {len(FILES)} deltas to a test copy, preserving the relative paths.
For each file, run xdelta3 -d -s original delta output.
The output name is the delta filename without the .xdelta suffix.
Check the hashes below against your originals and patched files.

Name entry in Vita3K: copy vita3k/PCSG01042.psv to the "cheats" folder in the
emulator's data folder and leave Enable cheats on. It gives one English keyboard
and names of up to 12 characters. It needs a Vita3K build that reads .psv cheat files.
Without it, including on a Vita, the A, 1 and & keys open the letters, numbers and
symbols, names have up to four characters and the default name shows in Japanese
on this form and in the save list. Do not use the file with a cheat plugin on a Vita.
The episode includes English subtitles for spoken dialogue.
Staff names with uncertain readings keep their original spelling.
Tested with headless Vita3K. Physical Vita compatibility is unverified.

Relative path, source SHA-256, result SHA-256
"""
        archive.writestr("README.txt",guide+"\n".join(manifest))
        archive.writestr("vita3k/"+name_patch.NAME,name_patch.render())
        for rel in FILES:
            delta = qa/"delta"/rel.with_suffix(rel.suffix+".xdelta")
            archive.write(delta,delta.relative_to(qa/"delta"))
    with ZipFile(target) as archive:
        check(archive.testzip() is None,"Package error")
    print(target)


if __name__=="__main__":
    main()







