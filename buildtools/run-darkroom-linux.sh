#!/usr/bin/env bash
set -e
base="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
[[ ! -d "$base/data" ]] || export LMMS_DATA_DIR="$base/data"
[[ ! -d "$base/plugins" ]] || export LMMS_PLUGIN_DIR="$base/plugins"
if [[ -d /usr/lib/carla ]]; then
  export LD_LIBRARY_PATH="/usr/lib/carla:$base:$base/plugins${LD_LIBRARY_PATH:+:$LD_LIBRARY_PATH}"
fi
export DARKROOM_CARLA_BRIDGE_DIR="$base"
export WINEDLLPATH="$base${WINEDLLPATH:+:$WINEDLLPATH}"
export WINEPREFIX="${DARKROOM_WINEPREFIX:-$HOME/.local/share/lmms-darkroom/wine}"

# Keep Wine's debugger from opening a modal window if a bridge faults.
# Wine still reports the fault in the terminal.
if [[ "${WINEDLLOVERRIDES:-}" != *winedbg* ]]; then
  export WINEDLLOVERRIDES="${WINEDLLOVERRIDES:+$WINEDLLOVERRIDES;}winedbg.exe=d"
fi

# Carla 2.5 uses X11 window IDs to attach Wine plugin editors. Qt's
# Wayland window IDs are not X11 windows and can crash Carla on Show GUI.
if [[ -n "${DISPLAY:-}" && ( "${XDG_SESSION_TYPE:-}" == wayland || -n "${WAYLAND_DISPLAY:-}" ) ]]; then
  export QT_QPA_PLATFORM="${QT_QPA_PLATFORM:-xcb}"
fi

# A named output is optional. When configured, never silently choose speakers.
case "${1:-}" in
  -h|--help|-v|--version|dump|compress|upgrade|makebundle) exec "$base/lmms" "$@" ;;
esac
device="${DARKROOM_AUDIO_DEVICE:-}"
config="${XDG_CONFIG_HOME:-$HOME/.config}/lmms-darkroom/audio-device"
if [[ -z "$device" && -f "$config" ]]; then
  IFS= read -r device < "$config" || true
fi
if [[ -n "$device" ]]; then
  if ! sink="$(/usr/bin/python3 "$base/resolve-darkroom-audio.py" "$device")"; then
    command -v notify-send >/dev/null && notify-send "Darkroom audio unavailable" "Connect $device and restart Darkroom." || true
    exit 1
  fi
  export DARKROOM_AUDIO_SINK="$sink" PULSE_SINK="$sink"
fi
exec "$base/lmms" "$@"
