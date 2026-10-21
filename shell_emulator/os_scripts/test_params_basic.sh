#!/usr/bin/env bash
# Проверка параметров командной строки эмулятора (этап 2), часть 1.
# Каждый вызов открывает окно эмулятора; закройте окно или введите exit,
# чтобы перейти к следующему вызову. Параметры печатаются в терминал.
cd "$(dirname "$0")/.."

echo "=== 1. Без параметров ==="
./run.sh

echo "=== 2. Только --vfs ==="
./run.sh --vfs vfs/minimal.xml

echo "=== 3. Только --script ==="
./run.sh --script scripts/stage2_demo.txt

echo "=== 4. Оба параметра ==="
./run.sh --vfs vfs/minimal.xml --script scripts/stage2_demo.txt
