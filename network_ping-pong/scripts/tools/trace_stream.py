#!/usr/bin/env python3
"""Обёртка над strace для отслеживания send/recv в выбранной программе."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path
from typing import List


def build_command(binary: Path, extra_args: List[str]) -> List[str]:
    """Формирует команду strace с нужными фильтрами."""

    return [
        "strace",
        "-f",  # следить за дочерними процессами
        "-e",
        "trace=sendto,sendmsg,recvfrom,recvmsg",
        "-s",
        "128",  # печатать первые 128 байтов буфера
        "-xx",  # показывать данные в hex и ASCII
        str(binary),
        *extra_args,
    ]


def main() -> None:
    """CLI-вход."""

    parser = argparse.ArgumentParser(
        description=(
            "Запускает указанный бинарник через strace и показывает вызовы"
            " send/recv с данными (hex+ASCII)."
        )
    )
    parser.add_argument("binary", help="Путь к исполняемому файлу (сервер или клиент).")
    parser.add_argument(
        "args",
        nargs=argparse.REMAINDER,
        help="Дополнительные аргументы для запускаемого бинарника.",
    )
    args_parsed = parser.parse_args()

    if shutil.which("strace") is None:
        sys.exit("strace не найден в PATH. Установите strace и повторите.")

    binary_path = Path(args_parsed.binary)
    if not binary_path.exists():
        sys.exit(f"Бинарник {binary_path} не существует.")

    command = build_command(binary_path, args_parsed.args)

    print("Выполняю:", " ".join(command))
    try:
        subprocess.run(command, check=True)
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)


if __name__ == "__main__":
    main()

