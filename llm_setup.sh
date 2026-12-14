#!/usr/bin/env bash
set -euo pipefail

HF_CACHE_DIR="${HF_CACHE_DIR:-/data/models/hf_cache}"
VENV_DIR="${VENV_DIR:-$HOME/vllm-env}"
GPU_TYPE="${GPU_TYPE:-nvidia}"
MODEL_NAME="${MODEL_NAME:-Qwen/Qwen3.6-27B-FP8}"
MAX_MODEL_LEN="${MAX_MODEL_LEN:-32768}"
START_SERVER="${START_SERVER:-True}"

if [ "$GPU_TYPE" = "nvidia" ]; then
    if ! command -v nvidia-smi &> /dev/null; then
        echo "Ошибка: nvidia-smi не найден. Убедитесь, что установлены драйверы NVIDIA."
        exit 1
    fi
    nvidia-smi --query-gpu=name,memory.total --format=csv,noheader
elif [ "$GPU_TYPE" = "amd" ]; then
    if ! command -v rocm-smi &> /dev/null; then
        echo "Ошибка: rocm-smi не найден. Проверьте установку ROCm."
        exit 1
    fi
fi

mkdir -p "$HF_CACHE_DIR"
export HF_HOME="$HF_CACHE_DIR"

if ! grep -q "export HF_HOME=" "$HOME/.bashrc"; then
    echo "export HF_HOME=\"$HF_CACHE_DIR\"" >> "$HOME/.bashrc"
fi

if ! command -v uv &> /dev/null; then
    curl -LsSf https://astral.sh | sh
    export PATH="$HOME/.local/bin:$PATH"
fi

uv venv "$VENV_DIR" --python 3.12 --seed
source "$VENV_DIR/bin/activate"

if [ "$GPU_TYPE" = "nvidia" ]; then
    uv pip install vllm --torch-backend=auto
elif [ "$GPU_TYPE" = "amd" ]; then
    uv pip install vllm --extra-index-url https://vllm.ai
else
    echo "Неизвестный GPU_TYPE: $GPU_TYPE"
    exit 1
fi

if [ "$START_SERVER" = "true" ]; then
    vllm serve "$MODEL_NAME" --max-model-len "$MAX_MODEL_LEN" &
    SERVER_PID=$!

    echo "Ожидание готовности API на http://localhost:8000/v1/models ..."
    for i in {1..60}; do
        if curl -s http://localhost:8000/v1/models > /dev/null; then
            echo "Сервер успешно запущен (PID: $SERVER_PID)!"
            curl -s http://localhost:8000/v1/models
            echo ""
            wait $SERVER_PID
            exit 0
        fi
        sleep 5
    done
    echo "Таймаут ожидания запуска сервера"
else
    echo "Для запуска выполните:"
    echo "  source $VENV_DIR/bin/activate && vllm serve $MODEL_NAME --max-model-len $MAX_MODEL_LEN"
fi
