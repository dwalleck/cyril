#!/bin/bash
# host lane 3.1.0 -> 3.12.0: every reusable static script over the 20-version chain (3.6.1, 3.7.0 absent at run time)
set -u
S=/home/dwalleck/repos/cyril/experiments/conductor-spike
R=$S/audit-3.12.0/host/raw
T=$S/audit-3.12.0/host/tmp
B=$HOME/.local/share/kiro-research/binaries
VERS=(3.1.0 3.2.0 3.2.1 3.3.0 3.4.0 3.5.0 3.6.0 3.6.2 3.7.1 3.8.0 3.8.1 3.8.2 3.9.0 3.10.0 3.10.1 3.10.2 3.10.3 3.11.0 3.11.1 3.12.0)
D=(); H=(); VC=()
for v in "${VERS[@]}"; do d=$B/$v/extracted/kirocli/bin; D+=($d); VC+=($v:$d); H+=($d/kiro-cli); done
cd $R
python3 -I $S/static-rollout-3.12.0.py $R/rollout "${H[@]}" > rollout.log 2>&1; echo rollout $?
python3 -I $S/static-host-settings-3.12.0.py "${H[@]}" > settings.log 2>&1; echo settings $?
python3 -I $S/static-doc-manifests-3.12.0.py $R/docman "${H[@]}" > docman.log 2>&1; echo docman $?
python3 -I $S/static-host-serde-3.12.0.py $T/serde "${H[@]}" > serde.log 2>&1; echo serde $?
python3 -I $S/static-host-methods-3.12.0.py $T/strings 3.1.0:kiro-cli 3.12.0:kiro-cli > methods.log 2>&1; echo methods $?
python3 -I $S/static-host-deps-3.12.0.py $T/strings 3.1.0:kiro-cli 3.12.0:kiro-cli > deps.log 2>&1; echo deps $?
python3 -I $S/static-host-env-3.12.0.py $R/env "${D[@]}" > env.log 2>&1; echo env $?
python3 -I $S/static-host-paths-3.12.0.py $T/paths "${D[@]}" > paths.log 2>&1; echo paths $?
python3 -I $S/static-host-srcloc-3.12.0.py $T/srcloc "${VC[@]}" > srcloc.log 2>&1; echo srcloc $?
echo ALL-DONE
