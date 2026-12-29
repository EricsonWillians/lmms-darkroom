# LMMS: Darkroom

Darkroom is a fork of [LMMS](https://github.com/LMMS/lmms) for working with
locally downloaded Splice sounds. The original LMMS license and attribution
remain in place.

## Use the Splice Library

1. Download sounds using your Splice account. On Linux, Splice supports
   downloading samples from its website in a browser. The Windows
   `splice.exe` installer is not required for this workflow.
2. Open **Splice Library** in the LMMS sidebar.
3. Select **Choose Splice folder…** and choose the directory containing your
   downloaded sounds. The choice is saved in the Darkroom configuration.
4. Browse folders or search by filename. Press and hold a sample to preview
   it, then drag it onto a sample track or an existing sample clip. The
   context menu can also send it to a new sample track or AudioFileProcessor.
5. Use the refresh button after adding files to the folder.

Darkroom also accepts a single readable local audio file dropped from a file
manager onto a sample track or sample clip. Supported formats depend on the
LMMS build. WAV is recommended for the widest compatibility. Dropping a file
on an existing clip replaces its sample. Project files reference the audio
at its current location, so keep the files there when reopening projects.

Darkroom reads local files. Splice Bridge preview synchronization, account
sign-in, cloud browsing, and automatic downloads are not implemented.
Splice lists its desktop app and Bridge for Windows and macOS, and Bridge
requires VST3 or AU support. The downloaded Windows installer alone does not
provide a Linux integration.

## Windows instruments on Linux

Darkroom can host Windows VST3 instruments through Carla Rack and Wine.
This is an experimental compatibility path. Vendor activation and plugin
behavior depend on the plugin and Wine version. Install only plugins you
are licensed to use through their official installers.

On Ubuntu, install Carla, Wine and the matching `carla-bridge-win64` package
and its `carla-bridge-wine64` dependency. Build with Carla enabled using
`carla-dev`. Place `carla-discovery-win64.exe`, `carla-bridge-win64.exe`
and `jackbridge-wine64.dll` beside the Darkroom executable. Use a dedicated
Wine prefix for the official plugin installers. The example below assumes
the executable and helper are in the same directory.

```bash
export WINEPREFIX="$HOME/.local/share/lmms-darkroom/wine"
wine /path/to/official-installer.exe
/usr/bin/python3 ./configure-darkroom-carla.py --prefix "$WINEPREFIX"
export WINEDLLPATH="$PWD"
export LD_LIBRARY_PATH="/usr/lib/carla:$PWD${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
./lmms
```

The helper scans the prefix's standard VST3 directory and updates Carla's
shared plugin database and experimental bridge settings. To scan specific
binaries, pass their paths as positional arguments. If running the helper
from the source tree, provide `--bridge-dir /path/to/darkroom-build`.
In Darkroom, add **Carla Rack** from the instrument plugins, open **Show GUI**,
and use the add button to select the instrument. Darkroom looks for the
bridge beside the executable. Set `DARKROOM_CARLA_BRIDGE_DIR` to override
that directory. Restart Darkroom after changing bridge settings. Complete any vendor
activation in the plugin's own interface. The Splice Library sidebar is for
audio samples and has no role in instrument installation.

## Build

Follow the upstream [LMMS build instructions](https://github.com/LMMS/lmms/wiki/Compiling)
for your platform and dependencies. Initialize the submodules before building.

```bash
git clone --recurse-submodules https://github.com/EricsonWillians/lmms-darkroom.git
cd lmms-darkroom
cmake -S . -B build -G Ninja -DCMAKE_BUILD_TYPE=Release
cmake --build build
ctest --test-dir build --output-on-failure
```

LMMS's build system may initialize submodules during configuration. The
executable retains the name `lmms` for compatibility. The Darkroom window
title and its separate `.lmms-darkroomrc.xml` configuration distinguish it
from an installed LMMS. Installed workspaces default to
`Documents/lmms-darkroom`.

## Upstream

The fork tracks [LMMS](https://github.com/LMMS/lmms) and is distributed under
the terms in [LICENSE.txt](LICENSE.txt). Splice is a separate service. This
project does not include Splice software or sounds.
