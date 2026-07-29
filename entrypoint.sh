#!/bin/bash

# Start SGLang server in the background
# We assume the model is downloaded or mapped via volume
python3.12 -m sglang.launch_server \
    --model baidu/Unlimited-OCR \
    --served-model-name Unlimited-OCR \
    --port 10000 \
    --host 127.0.0.1 &

# Wait for server to be ready
echo "Waiting for OCR server to start..."
until curl -s http://127.0.0.1:10000/health > /dev/null; do
  sleep 5
  echo "Still waiting..."
done
echo "OCR Server is up!"

if [ "$RUN_MODE" = "telegram" ]; then
    echo "Starting Telegram Bot..."
    python3.12 src/api/telegram_bot.py
else
    echo "Starting FastAPI Application..."
    python3.12 src/api/main.py
fi
