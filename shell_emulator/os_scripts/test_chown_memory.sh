#!/usr/bin/env bash
# Проверка, что chown меняет VFS только в памяти (этап 5):
# контрольная сумма XML-файла до и после работы эмулятора совпадает.
cd "$(dirname "$0")/.."

before=$(sha256sum vfs/deep.xml | cut -d' ' -f1)
echo "SHA-256 до запуска:    $before"

./run.sh --vfs vfs/deep.xml --script scripts/stage5_chown.txt

after=$(sha256sum vfs/deep.xml | cut -d' ' -f1)
echo "SHA-256 после запуска: $after"

if [ "$before" = "$after" ]; then
    echo "OK: XML-файл VFS не изменился"
else
    echo "ОШИБКА: XML-файл VFS изменился" >&2
    exit 1
fi
