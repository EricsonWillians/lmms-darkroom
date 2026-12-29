#!/usr/bin/env python3
"""Resolve an exact PulseAudio sink description, reconnecting a paired headset if needed."""
import argparse
import json
import subprocess
import sys
import time


def run(*args):
    return subprocess.run(args, text=True, capture_output=True, timeout=12, check=True).stdout


def find_sink(name):
    sinks = json.loads(run("pactl", "--format=json", "list", "sinks"))
    matches = [s["name"] for s in sinks
               if s.get("description", "").casefold() == name.casefold()]
    if len(matches) > 1:
        raise RuntimeError("Multiple audio outputs match " + name)
    return matches[0] if matches else None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="exact audio output description")
    args = parser.parse_args()
    try:
        sink = find_sink(args.name)
        if not sink:
            for line in run("bluetoothctl", "devices", "Paired").splitlines():
                fields = line.split(" ", 2)
                if len(fields) == 3 and fields[0] == "Device" and fields[2].casefold() == args.name.casefold():
                    run("bluetoothctl", "connect", fields[1])
                    for _ in range(20):
                        time.sleep(0.5)
                        sink = find_sink(args.name)
                        if sink:
                            break
                    break
        if not sink:
            raise RuntimeError("Audio output is unavailable. Connect " + args.name + " and retry.")
        print(sink)
        return 0
    except (OSError, ValueError, RuntimeError, subprocess.SubprocessError) as exc:
        print("Darkroom audio:", exc, file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
