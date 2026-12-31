"""Redirect the UFN opening in a disposable smoke-test copy to an existing scene."""
import re
from scenario import QA, UnityPy, archive, check, verify
from repack import RESOURCES, repack


def redirect(path, scene):
    check(re.fullmatch(r"kboTEXT_[0-9a-z_]+",scene),"Invalid scene name")
    check(path.name=="archive.psarc" and any(p.name.startswith("vita3k-preview-") for p in path.parents),
          "Only disposable runtime copies support probes")
    source = QA/"verified/archive.psarc"
    data = dict(archive(source))[RESOURCES]
    env = UnityPy.load(data)
    scripts = {o.peek_name():o for o in env.objects if o.type.name=="TextAsset"}
    check(scene in scripts,"Unknown scenario")
    obj = scripts["kboTEXT_50ufn_01"]
    asset = obj.read()
    command = f'[next storage="{scene}.txt"]'
    if scene == "kboTEXT_02kon_21":
        script = scripts[scene].read().m_Script
        start = script.index('[next target=*name01_01 eval="!(f.isDefaultName)"]')
        command = "[海 昼]\r\n" + script[start:]
    if scene == "kboTEXT_01toto_31":
        # Preserve the actual final narration, still transition and movie command.
        script = scripts[scene].read().m_Script
        start = script.index("My dearest friend in the world,")
        command = "[ev01_07a]\r\n" + script[start:]
    if scene == "kboTEXT_50ufn_09_01":
        # Skip the volleyball dialogue in the test copy and enter the opponent picker.
        script = scripts[scene].read().m_Script
        start = script.index("*select99_01|")
        command = "[海 昼]\r\n" + script[start:]
    asset.m_Script = "#replay_50ufn_01\r\n\r\n"+command+"\r\n"
    asset.save()
    edited = env.file.save()
    verify(UnityPy.load(data),edited,{obj.path_id:asset.m_Script})
    path.write_bytes(repack(source.read_bytes(),edited))
    check(dict(archive(path))[RESOURCES]==edited,"Probe readback failed")
    print("Temporary scene redirect",scene,flush=True)
