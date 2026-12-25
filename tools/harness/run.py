#!/usr/bin/env python3
"""Runs a harness script in its own throwaway game instance and collects the screenshots.

    tools/harness/run.py script.txt [--out DIR] [--build build-cmake] [--timeout 120] [--size 640x480] [--show]
    tools/harness/run.py -c 'boot LEVEL_BOB 1; wait 60; shot bob.png'

Screenshots named in the script (`shot name.png`) end up in --out (default: the current directory).
"""
import argparse, json, os, pathlib, re, shutil, signal, subprocess, sys, tempfile

REPO = pathlib.Path(__file__).resolve().parents[2]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("script", nargs="?")
    ap.add_argument("-c", "--commands", help="script text, `;` separates commands")
    ap.add_argument("--out", default=".")
    ap.add_argument("--build", default=str(REPO / "build-cmake"))
    ap.add_argument("--timeout", type=float, default=180)
    ap.add_argument("--size", default="640x480")
    ap.add_argument("--opengl", action="store_true")
    ap.add_argument("--show", action="store_true", help="show the window")
    ap.add_argument("--save", help="folder with save files to start from")
    ap.add_argument("--keep", action="store_true", help="keep the instance folder and print its path")
    args = ap.parse_args()

    text = args.commands.replace(";", "\n") if args.commands else pathlib.Path(args.script).read_text()
    out = pathlib.Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    build = pathlib.Path(args.build).resolve()
    home = pathlib.Path(tempfile.mkdtemp(prefix="sm64-harness-"))
    code = 1
    try:
        for name in ("Ghostship", "sm64.o2r", "ghostship.o2r", "assets", "config.yml", "gamecontrollerdb.txt",
                     "libtcc.dylib", "libultraship"):
            if (build / name).exists():
                os.symlink(build / name, home / name)
        (home / "mods").mkdir()
        (home / "logs").mkdir()
        if args.save:
            shutil.copytree(args.save, home / "saves")
        width, height = (int(v) for v in args.size.split("x"))
        config = {
            "CVars": {
                "gSettings": {"Volume": {"Master": 0}, "VsyncEnabled": 0, "OpenMenuBar": 0, "InterpolationFPS": 30},
                "gEnhancements": {"DisableDrawDistance": 0},
                "gOpenWindows": {"Notifications": 0},
            },
            "Window": {
                "AudioBackend": "coreaudio",
                "Backend": {"Id": 1, "Name": "OpenGL"} if args.opengl else {"Id": 3, "Name": "Metal"},
                "Fullscreen": {"Enabled": False},
                # A Retina drawable is twice the window size.
                "Width": width // 2, "Height": height // 2, "PositionX": 40, "PositionY": 40,
            },
        }
        (home / "ghostship.cfg.json").write_text(json.dumps(config))

        shots = []

        def raw(match):
            name = match.group(1)
            path = home / f"shot{len(shots)}.ppm"
            shots.append((path, out / name))
            return f"shot {path}"

        text = re.sub(r"(?m)^\s*shot\s+(\S+)", raw, text)
        text = re.sub(r"(?m)^\s*record\s+(\S+\.wav)", lambda match: f"record {out / match.group(1)}", text)
        script = home / "script.txt"
        script.write_text(text)
        env = dict(os.environ, SM64_HARNESS=str(script))
        if args.show:
            env["SM64_HARNESS_SHOW"] = "1"
        else:
            env["SDL_MAC_BACKGROUND_APP"] = "1"
        log = open(home / "stderr.log", "wb")
        proc = subprocess.Popen(["./Ghostship"], cwd=home, env=env, stdout=subprocess.PIPE, stderr=log,
                                start_new_session=True)
        try:
            stdout, _ = proc.communicate(timeout=args.timeout)
            code = proc.returncode
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            stdout, _ = proc.communicate()
            print(f"TIMEOUT after {args.timeout:.0f}s")
            code = 124
        keep = re.compile(r"^(STATE|TRACE|OBJ|FLOOR|SHOT|ECHO|PASS|FAIL|HARNESS|SURFACES|MUSIC|RECORD|DBG|  at)")
        for line in stdout.decode("utf-8", "replace").splitlines():
            if keep.match(line):
                for path, final in shots:
                    line = line.replace(str(path), str(final))
                print(line)
        if code not in (0, 3, 124):
            print(f"CRASH exit code {code}")
            err = (home / "stderr.log").read_text("utf-8", "replace").splitlines()
            print("\n".join(err[-40:]))
        from PIL import Image
        for path, final in shots:
            if path.exists():
                final.parent.mkdir(parents=True, exist_ok=True)
                image = Image.open(path)
                if image.size != (width, height):
                    image = image.resize((width, height), Image.LANCZOS)
                image.save(final)
    finally:
        if args.keep:
            print("instance:", home)
        else:
            shutil.rmtree(home, ignore_errors=True)
    sys.exit(code)


if __name__ == "__main__":
    main()
