"""Check PCSG01042 and start a muted, isolated headless Vita3K session."""
import argparse
import os
os.environ["SDL_JOYSTICK_DIRECTINPUT"] = "0"
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys

from title import EXPECTED, WORK, parse, sha, SFO_HASH


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=WORK / "emulator/vita3k-headless")
    parser.add_argument("--launch", action="store_true")
    parser.add_argument("--preview",action="store_true",help="Check or launch the current preview in an isolated copy")

    parser.add_argument("--backend", choices=["OpenGL", "Vulkan"])
    args = parser.parse_args()
    root = args.root.resolve()
    controller = Path.home() / ".codex/skills/vita3k-ai/scripts/play.py"
    fs = root / "portable/fs"
    game = EXPECTED["TITLE_ID"]
    app = fs / "ux0/app" / game
    update = fs / "ux0/patch" / game
    metadata = app / "sce_sys/param.sfo"
    files = [controller, root / "Vita3K.exe", root / "vita3k_headless.py",
             root / "vita3k_states.py", app / "eboot.bin", metadata]
    issues = [f"Missing {path}" for path in files if not path.is_file()]
    if not (fs / "vs0").is_dir():
        issues.append("Missing firmware directory portable/fs/vs0")
    if update.exists():
        issues.append(f"Review the installed update before baseline testing: {update}")
    if metadata.is_file():
        data = metadata.read_bytes()
        if sha(data) != SFO_HASH:
            issues.append("Installed SFO differs from the verified base package")
        else:
            parse(data)
            print("Verified base metadata", EXPECTED)
    if issues:
        parser.error("\n".join(issues))
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%S.%fZ")
    from scenario import BUILD
    name = BUILD+"-preview" if args.preview else "0.1.0-base"

    out = WORK / "ui" / f"{name}-{stamp}"
    command = [sys.executable, "-B", "-u", str(controller), game, "--root", str(root),
               "--out", str(out)]
    if args.backend:
        command.extend(["--backend", args.backend])
    if args.preview:
        import tempfile
        sys.path.insert(0, str(root))
        from vita3k_states import clone
        from patch_game import FILES
        for relative, original in FILES.items():
            patch = WORK/"qa"/BUILD/"verified"/relative
            if sha((app/relative).read_bytes())!=original:
                parser.error("Unexpected source "+str(relative))
            if sha(patch.read_bytes())!=sha((WORK/"qa"/BUILD/relative if relative.name!="param.sfo" else WORK/"qa"/BUILD/"title-preview.sfo").read_bytes()):
                parser.error("Preview mismatch "+str(relative))
            print("Verified preview",relative,flush=True)
        if args.launch:
            with tempfile.TemporaryDirectory(dir=root.parent,prefix="vita3k-preview-") as tmp:
                copy = clone(root/"Vita3K.exe",game,Path(tmp)/"runtime").parent
                for client in ("vita3k_headless.py","vita3k_states.py"):
                    (copy / client).write_bytes((root / client).read_bytes())
                for relative in FILES:

                    target = copy/app.relative_to(root)/relative
                    target.write_bytes((WORK/"qa"/BUILD/"verified"/relative).read_bytes())
                command[command.index("--root")+1] = str(copy)
                return subprocess.call(command + ["--in-place"])
        return 0
    print(subprocess.list2cmdline(command), flush=True)
    if args.launch:
        return subprocess.call(command + ["--in-place"])
    return 0


if __name__ == "__main__":
    sys.exit(main())





