# Shared settings for running Rocket League and RLBotServer on macOS with Obelisk's Wine engine.
# Everything lives in a private prefix inside this project, so Obelisk's own prefixes and saves are never touched.
OBELISK="$HOME/Library/Application Support/com.zagrios.obelisk"
VOILE="${VOILE:-$(ls -d "$OBELISK"/Voile/v* | sort -V | tail -1)}"
RL_DIR="${RL_DIR:-$(ls -d "$OBELISK"/Games/Epic/*/Binaries/Win64 2>/dev/null | head -1)}"
SERVER_PORT="${SERVER_PORT:-26234}"; GAME_PORT="${GAME_PORT:-26233}"
export WINEPREFIX="${WINEPREFIX:-$ROOT/.wine}" WINEMSYNC=1 WINEDEBUG="${WINEDEBUG:--all}"
export WINEDLLPATH_PREPEND="$VOILE/lib/dxmt" CX_ACTIVE_GRAPHICS_BACKEND=dxmt DOTNET_EnableWriteXorExecute=0
WINE="$VOILE/bin/wine"
