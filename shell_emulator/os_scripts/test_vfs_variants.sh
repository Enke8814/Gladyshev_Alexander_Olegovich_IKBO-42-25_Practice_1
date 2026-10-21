#!/usr/bin/env bash
# Проверка работы эмулятора с разными вариантами VFS (этап 3).
# Каждый вызов открывает окно; закройте его или введите exit.
cd "$(dirname "$0")/.."

echo "=== 1. Минимальная VFS (только корень) ==="
./run.sh --vfs vfs/minimal.xml --script scripts/stage3_all.txt

echo "=== 2. VFS с несколькими файлами (есть base64) ==="
./run.sh --vfs vfs/several_files.xml --script scripts/stage3_all.txt

echo "=== 3. VFS с вложенностью не менее 3 уровней ==="
./run.sh --vfs vfs/deep.xml --script scripts/stage3_all.txt

echo "=== 4. Без --vfs: пустая VFS в памяти ==="
./run.sh --script scripts/stage3_all.txt
