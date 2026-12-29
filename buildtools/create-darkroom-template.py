#!/usr/bin/env python3
"""Create a new LMMS project template containing installed Carla VST3 instruments."""
import argparse
from pathlib import Path
import xml.etree.ElementTree as ET

# Number of upgrade methods in this version of DataFile.cpp.
PROJECT_FORMAT_VERSION = "32"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--plugin", action="append", required=True, metavar="NAME=PATH",
                        help="display name and path to the installed VST3 binary")
    parser.add_argument("--volume", action="append", type=int, help="track volume percent, once per plugin")
    args = parser.parse_args()
    plugins = []
    for item in args.plugin:
        name, sep, filename = item.partition("=")
        path = Path(filename).expanduser().resolve()
        if not name or not sep or not path.is_file():
            parser.error("Expected NAME=PATH to an existing VST3 binary: " + item)
        plugins.append((name, path))

    volumes = args.volume or [100] * len(plugins)
    if len(volumes) != len(plugins) or any(v < 0 or v > 200 for v in volumes):
        parser.error("--volume must be supplied once per plugin, between 0 and 200")

    root = ET.Element("lmms-project", type="song", version=PROJECT_FORMAT_VERSION,
                      creator="LMMS", creatorversion="1.3.0-alpha")
    ET.SubElement(root, "head", bpm="140", mastervol="100", masterpitch="0")
    tracks = ET.SubElement(ET.SubElement(root, "song"), "trackcontainer", type="song")
    for (name, path), volume in zip(plugins, volumes):
        track = ET.SubElement(tracks, "track", type="0", name=name)
        instrument_track = ET.SubElement(track, "instrumenttrack", vol=str(volume), pan="0",
                                         pitch="0", basenote="57")
        instrument = ET.SubElement(instrument_track, "instrument", name="carlarack")
        rack = ET.SubElement(instrument, "carlarack")
        project = ET.SubElement(rack, "CARLA-PROJECT", VERSION="2.5.8")
        plugin = ET.SubElement(project, "Plugin")
        info = ET.SubElement(plugin, "Info")
        for tag, value in (("Type", "VST3"), ("Name", name), ("Binary", str(path)),
                           ("Label", name), ("UniqueID", "0")):
            ET.SubElement(info, tag).text = value
        ET.SubElement(ET.SubElement(plugin, "Data"), "Active").text = "Yes"
    ET.indent(root)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open("xb") as out:
        out.write(b'<?xml version="1.0" encoding="UTF-8"?>\n<!DOCTYPE lmms-project>\n')
        ET.ElementTree(root).write(out, encoding="utf-8", xml_declaration=False)


if __name__ == "__main__":
    main()
