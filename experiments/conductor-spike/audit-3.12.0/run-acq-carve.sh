#!/usr/bin/env bash
# serial: acquire then carve each release after OLD=3.1.0
cd /home/dwalleck/repos/cyril/experiments/conductor-spike/audit-3.12.0
V=(3.2.0 3.2.1 3.3.0 3.4.0 3.5.0 3.6.0 3.6.1 3.6.2 3.7.0 3.7.1 3.8.0 3.8.1 3.8.2 3.9.0 3.10.0 3.10.1 3.10.2 3.10.3 3.11.0 3.11.1 3.12.0)
for v in "${V[@]}"; do ./acquire-all.sh "$v"; ./carve-all.sh "$v"; done
echo RUN-ACQ-CARVE-DONE
