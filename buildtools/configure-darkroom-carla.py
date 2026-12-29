#!/usr/bin/env python3
"""Register installed 64-bit Windows VST3s in Carla's plugin database on Linux."""
import argparse
import os
from pathlib import Path
import sys


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--bridge-dir", type=Path, default=Path(__file__).resolve().parent,
                        help="directory containing carla-discovery-win64.exe")
    parser.add_argument("--prefix", type=Path, default=Path(os.environ.get(
        "DARKROOM_WINEPREFIX", "~/.local/share/lmms-darkroom/wine")).expanduser(),
        help="Wine prefix containing the installed plugins")
    parser.add_argument("plugins", nargs="*", type=Path,
                        help="optional paths to individual Windows VST3 binaries")
    args = parser.parse_args()
    bridge = args.bridge_dir.resolve()
    prefix = args.prefix.expanduser().resolve()
    scanner = bridge / "carla-discovery-win64.exe"
    if not scanner.is_file():
        parser.error("Carla's 64-bit Windows discovery program is missing from --bridge-dir")
    os.environ["WINEPREFIX"] = str(prefix)
    os.environ["WINEDLLPATH"] = str(bridge) + (":" + os.environ["WINEDLLPATH"] if os.environ.get("WINEDLLPATH") else "")
    os.environ["WINEDEBUG"] = "-all"
    sys.path.insert(0, "/usr/share/carla")
    try:
        from carla_database import checkPluginVST3
        from carla_shared import QSafeSettings
    except ImportError as exc:
        parser.error("Install Carla and its Python Qt dependencies first: " + str(exc))
    if args.plugins:
        files = [p.expanduser().resolve() for p in args.plugins]
    else:
        root = prefix / "drive_c/Program Files/Common Files/VST3"
        files = sorted(p for p in root.rglob("*") if p.is_file() and p.suffix.lower() == ".vst3")
    if not files:
        parser.error("No VST3 binaries found in the Wine prefix")
    scans = []
    for path in dict.fromkeys(files):
        if not path.is_file():
            parser.error("VST3 binary not found: " + str(path))
        found = checkPluginVST3(str(path), str(scanner),
                                {"autoPrefix": True, "fallbackPrefix": "", "executable": "wine"})
        if not found:
            print("Discovery failed:", path, file=sys.stderr)
            return 1
        scans.append(found)
        print("Discovered:", ", ".join(p["name"] for p in found))
    db = QSafeSettings("falkTX", "CarlaDatabase2")
    targets = {str(p) for p in files}
    previous = db.value("Plugins/VST3_win64", [], list)
    previous = [group for group in previous
                if not any(p.get("filename") in targets for p in group)]
    db.setValue("Plugins/VST3_win64", previous + scans)
    for key in ("PluginDatabase/ShowVST3", "PluginDatabase/ShowBridgedWine",
                "PluginDatabase/ShowBridged", "PluginDatabase/ShowNative"):
        db.setValue(key, True)
    db.sync()
    settings = QSafeSettings("falkTX", "Carla2")
    for key in ("Main/Experimental", "Experimental/PluginBridges", "Experimental/WineBridges"):
        settings.setValue(key, True)
    settings.sync()
    print("Carla's shared plugin database and bridge settings were updated.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
