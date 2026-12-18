#!/bin/bash
# --help sweep of ARCHIVED 3.x binaries (never the installed one). Fresh temp HOME + XDG_DATA_HOME + XDG_CONFIG_HOME + XDG_RUNTIME_DIR
# per version under host/tmp/help-home; env -i; archive bin/ first on PATH. Every argv ends in --help/--help-all and is logged with rc.
set -u
L=/home/dwalleck/repos/cyril/experiments/conductor-spike/audit-3.12.0/host
OUT=$L/raw/help; TMPROOT=$L/tmp/help-home
mkdir -p "$OUT" "$TMPROOT"
LOG=$OUT/help.log; : > "$LOG"
for v in 3.1.0 3.2.0 3.2.1 3.3.0 3.4.0 3.5.0 3.6.0 3.6.2 3.7.1 3.8.0 3.8.1 3.8.2 3.9.0 3.10.0 3.10.1 3.10.2 3.10.3 3.11.0 3.11.1 3.12.0; do
  BIN=$HOME/.local/share/kiro-research/binaries/$v/extracted/kirocli/bin
  T=$(mktemp -d "$TMPROOT/$v-XXXX"); mkdir -p "$T/xdg" "$T/cfg" "$T/run"
  run() { local name=$1; shift
    local before=$(find "$T" -type f | wc -l)
    env -i HOME="$T" XDG_DATA_HOME="$T/xdg" XDG_CONFIG_HOME="$T/cfg" XDG_RUNTIME_DIR="$T/run" TERM=dumb NO_COLOR=1 KIRO_NO_AUTO_UPDATE=1 KIRO_DISABLE_TELEMETRY=1 PATH="$BIN:/usr/bin:/bin" timeout 20 "$BIN/kiro-cli" "$@" > "$OUT/$name-$v.txt" 2>&1 < /dev/null; local rc=$?
    local after=$(find "$T" -type f | wc -l)
    echo "$v $name rc=$rc files_in_tmp_home=$before->$after argv=[kiro-cli $*]" >> "$LOG"; }
  run help --help
  run help-all --help-all
  run acp acp --help
  run acp-v2 acp --agent-engine v2 --help
  run acp-v3 acp --agent-engine v3 --help
  run acp-client acp-client --help
  run chat chat --help
  run chat-us chat _ --help
  run chat-gkt chat _ get-kas-token --help
  run us _ --help
  run us-extract _ extract-runtime --help
  run us-cleanup _ cleanup-autocomplete-artifacts --help
  run agent agent --help
  run agent-upgrade agent upgrade --help
  run mcp mcp --help
  run mcp-add mcp add --help
  run mcp-idp mcp idp --help
  run settings settings --help
  run login login --help
  run logout logout --help
  run user user --help
  run whoami whoami --help
  run version version --help
  run update update --help
  run integrations integrations --help
  run serve serve --help
  run crew crew --help
  run diagnostic diagnostic --help
  run issue issue --help
  run uninstall uninstall --help
  run telemetry telemetry --help
  run memory memory --help
  run memories memories --help
  run sandbox sandbox --help
  run review review --help
  run internal internal --help
  run doctor doctor --help
  echo "$v leftover files: $(find "$T" -type f | sed "s|$T/||" | tr '\n' ' ')" >> "$LOG"
done
echo HELP-DONE >> "$LOG"
