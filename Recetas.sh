#!/bin/bash

cd "$(dirname "$0")"

VENV_FOLDER=".venv"

if [ ! -d "$VENV_FOLDER" ]; then
    echo "Virtual environment not found. Creating..."
    python3 -m venv "$VENV_FOLDER"
    echo "Virtual environment created. Installing requirements..."
    ./.venv/bin/pip install -r ./requirements.txt
    echo "Requirements installed."
fi

# Run Python script in background without terminal
nohup ./.venv/bin/python src/src/recipeManager.py > /dev/null 2>&1 &