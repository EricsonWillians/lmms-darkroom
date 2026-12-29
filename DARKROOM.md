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
