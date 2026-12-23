#!/bin/bash
# rejoue l'integralite du TP en une commande
if [ -f ".venv/bin/activate" ]; then
    source .venv/bin/activate
elif [ -f ".venv/Scripts/activate" ]; then
    source .venv/Scripts/activate
fi

export PYTHONUTF8=1
export PYTHONIOENCODING=utf-8
export MLFLOW_DISABLE_AGENT_HINT=1

python donnees.py # 1. donnees
for p in "100 4" "200 8" "300 12" "500 16" "600 24"; do
    set -- $p
    python src/train.py $1 $2 # 2. serie d'entrainements
done
echo "TP1 termine - consultez http://127.0.0.1:5000"
