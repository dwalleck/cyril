#!/bin/bash
# follow-up --help probes (daemon, kmux, settings list) on archived binaries; same isolation as help.sh
set -u
L=/home/dwalleck/repos/cyril/experiments/conductor-spike/audit-3.12.0/host
OUT=$L/raw/help; TMPROOT=$L/tmp/help-home; LOG=$OUT/help2.log; : > "$LOG"
for v in 3.5.0 3.6.0 3.6.2 3.9.0 3.11.1 3.12.0; do
  BIN=$HOME/.local/share/kiro-research/binaries/$v/extracted/kirocli/bin
  T=$(mktemp -d "$TMPROOT/$v-b-XXXX"); mkdir -p "$T/xdg" "$T/cfg" "$T/run"
  run() { local name=$1; shift
    env -i HOME="$T" XDG_DATA_HOME="$T/xdg" XDG_CONFIG_HOME="$T/cfg" XDG_RUNTIME_DIR="$T/run" TERM=dumb NO_COLOR=1 KIRO_NO_AUTO_UPDATE=1 KIRO_DISABLE_TELEMETRY=1 PATH="$BIN:/usr/bin:/bin" timeout 20 "$BIN/kiro-cli" "$@" > "$OUT/$name-$v.txt" 2>&1 < /dev/null
    echo "$v $name rc=$? files=$(find "$T" -type f | wc -l) argv=[kiro-cli $*]" >> "$LOG"; }
  run daemon daemon --help
  run daemon-connect daemon connect --help
  run daemon-start daemon start --help
  run kmux kmux --help
  run us-theme _ theme --help
  run us-bundled-skills _ bundled-skills --help
  run chat-us-upgrade chat _ upgrade-agent --help
  run chat-us-ensure chat _ ensure-session --help
  run chat-us-export chat _ export-session --help
  run chat-us-import chat _ import-session --help
done
echo HELP2-DONE >> "$LOG"
