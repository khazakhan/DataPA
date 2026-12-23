#!/bin/sh
# 🎯 KK-OC4x4RGUN monthly retrain (2026-12-20): rebuild features from our local charts (no site visit), retrain,
# check every set still predicts; on any failure put the previous model back. Old models kept as tools/oc44_model_YYYY-MM.pkl (git-ignored).
cd /home/khazakhan/DataScinceAnal || exit 1
M=tools/oc44_model.pkl; B=tools/oc44_model_$(date +%Y-%m).pkl
echo "===== $(date '+%F %T') monthly OC 4x4 retrain start"
cp $M $B || exit 1
if /usr/bin/python3 tools/oc44_study.py build && /usr/bin/python3 tools/oc44.py train && /usr/bin/python3 tools/oc44.py show | grep -c "OPEN 4" | grep -qx 24; then
  echo "retrain OK - model saved, previous kept as $B"
else
  cp $B $M; echo "RETRAIN FAILED - previous model restored"; exit 1
fi
# 🌅 SHUBHODAYAM Mangal OC model (2026-12-23): same monthly refresh from spl/charts/mg_*.txt (kept fresh by the nightly mail); restore on failure
G=tools/oc44mg_model.pkl; GB=tools/oc44mg_model_$(date +%Y-%m).pkl
cp $G $GB || exit 1
if /usr/bin/python3 tools/oc44mg.py train && /usr/bin/python3 tools/oc44mg.py check | grep -qx "charts OK 15"; then
  echo "Mangal OC retrain OK - previous kept as $GB"
else
  cp $GB $G; echo "MANGAL OC RETRAIN FAILED - previous model restored"; exit 1
fi
