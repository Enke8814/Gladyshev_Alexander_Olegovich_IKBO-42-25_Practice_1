#!/usr/bin/env bash
# Проверка сообщений об ошибках загрузки VFS (этап 3).
cd "$(dirname "$0")/.."

echo "=== 1. Файл VFS не найден ==="
./run.sh --vfs vfs/no_such_file.xml

echo "=== 2. Неверный XML (незакрытый тег) ==="
./run.sh --vfs vfs/broken.xml

echo "=== 3. Неверный корневой элемент ==="
./run.sh --vfs vfs/wrong_root.xml

echo "=== 4. Некорректные данные base64 ==="
./run.sh --vfs vfs/bad_base64.xml

echo "=== 5. Вместо файла указан каталог ==="
./run.sh --vfs vfs
