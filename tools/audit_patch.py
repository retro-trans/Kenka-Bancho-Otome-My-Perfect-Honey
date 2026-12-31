"""Re-extract the verified build and compare the visible text and control tokens."""
from collections import Counter
import json
import re
import text_limit
from scenario import QA, WORK, UnityPy, archive, check, records, RESOURCES, sha, PATH
from tables import TABLES, rows as battle_rows
from managed import ASSET, user_strings
from patch_game import FILES
from movies import SOURCES as MOVIES, verify as verify_movie
from zipfile import ZipFile

def load(name):
    records=json.loads((WORK/"translation/en"/f"{name}.en.json").read_text(encoding="utf8"))
    check(all(r["stage"]=="proofread" for r in records),"Review gap "+name)
    return {row["id"]:row for row in records}

def main():
    source=QA/"verified"
    original=UnityPy.load(dict(archive(PATH))[RESOURCES])
    env=UnityPy.load(dict(archive(source/"archive.psarc"))[RESOURCES])
    source_scripts={o.peek_name():o.read().m_Script for o in original.objects if o.type.name=="TextAsset" and not o.peek_name().endswith(".vol")}
    scenario=load("scenario")
    battle=load("battle")
    seen=set()
    seen_battle=set()
    counts=Counter()
    longest=(0,"")
    for item in env.objects:
        if item.type.name!="TextAsset" or item.peek_name().endswith(".vol"):continue
        name=item.peek_name()
        raw=item.read().m_Script
        if name in TABLES:
            for row in battle_rows(name,raw):
                key=row["id"]
                shown=row["jp"]
                if name=="tanka":
                    # The first two options carry a joining space.
                    check(shown.endswith(" ")==(int(key.split(":")[3])<2),"Missing join space "+key)
                # Lines may wrap to fit the bubble.
                check(shown.split()==battle[key]["en"].split(),"Battle mismatch "+key)
                seen_battle.add(key)
            continue
        if not (name.startswith("kboTEXT_") or name=="battle_bad" or name.endswith("replaylist")):
            check(raw==source_scripts[name],"Changed engine table "+name)
            continue
        # The alias adds six lines ahead of the original dynamic speaker.
        raw=re.sub(r'(?m)^\[next target=\*enplayer(\d+)custom eval="!\(f.isDefaultName\)"\]\r?\n【player/Hinako】\r?\n\[next target=\*enplayer\1end\]\r?\n\*enplayer\1custom\|\r?\n【player】\r?\n\*enplayer\1end\|\r?\n',"【player】\r\n",raw)
        check("enplayer" not in raw,"Incomplete speaker alias "+name)
        old=list(records(name,source_scripts[name]))
        new=list(records(name,raw))
        check(len(old)==len(new),"Changed row count "+name)
        longest=max(longest,text_limit.longest(new))
        for before,after in zip(old,new):
            key=before["id"]
            check(key==after["id"] and before["kind"]==after["kind"],"Changed row identity "+key)
            check(before["tokens"]==after["tokens"],"Changed control token "+key)
            text=after["jp"]
            if text.startswith("\u200b[主人公]"):text=text[1:]
            if scenario[key]["en"].startswith("[主人公]"):
                check(after["jp"].startswith("\u200b[主人公]"),"Missing inline name prefix "+key)
            if after["kind"]=="speaker":text=text.split("/",1)[-1]
            if after["kind"]=="choice":text=text.replace("\u2002"," ")
            check(text==scenario[key]["en"],"English mismatch "+key)
            seen.add(key)
            counts[after["kind"]]+=1
    print("Longest box",longest)
    check(longest[0]<=text_limit.LIMIT,"Dialogue box over the character limit")
    after7=dict(archive(source/"archive.psarc"))[text_limit.SCENE]
    check(after7==text_limit.reorder(dict(archive(PATH)))[text_limit.SCENE],"Dialogue component order")
    import scene_types
    before,after=dict(archive(PATH)),dict(archive(source/"archive.psarc"))
    for name in before:
        if before[name]!=after[name]:
            check(not scene_types.mismatches(before[name],after[name]),"Changed script numbers "+name)
    check(seen==scenario.keys() and seen_battle==battle.keys(),"Missing translations")
    print(counts,len(seen_battle),"battle rows",flush=True)
    literals={f"us:{k:06x}":text for k,_,text in user_strings((source/ASSET).read_bytes())}
    for key,row in load("managed").items():
        check(row["en"]==literals[key],"Managed mismatch "+key)
    for rel in MOVIES:
        from scenario import APP
        verify_movie(APP/rel,source/rel)
    package=WORK/"output"/f"PCSG01042-{QA.name}.zip"
    with ZipFile(package) as archive_file:
        summary=archive_file.read("README.txt").decode()
        check(len(archive_file.namelist())==len(FILES)+2,"Missing package files")
        import name_patch
        check(archive_file.read("vita3k/"+name_patch.NAME).decode()==name_patch.render(),"Wrong name patch")
        for rel,digest in FILES.items():
            delta=rel.with_suffix(rel.suffix+".xdelta")
            check(archive_file.read(delta.as_posix())==(QA/"delta"/delta).read_bytes(),"Wrong delta")
            check(f"{rel.as_posix()}  {digest}  {sha((source/rel).read_bytes())}" in summary,"Wrong manifest")
    print(len(FILES),"deltas in",package.name,sha(package.read_bytes()))

if __name__=="__main__":main()
