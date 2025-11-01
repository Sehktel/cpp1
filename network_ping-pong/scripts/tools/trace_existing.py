#!/usr/bin/env python3
"""Обёртка над strace для подключения к уже работающему процессу по PID."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys


def main() -> None:
    """CLI-вход."""

    parser = argparse.ArgumentParser(
        description=(
            "Подключается к существующему PID через strace и показывает"
            " send/recv (hex+ASCII)."
        )
    )
    parser.add_argument("pid", type=int, help="Идентификатор процесса.")
    parser.add_argument(
        "--follow-forks",
        action="store_true",
        help="Следить за дочерними процессами (strace -f).",
    )
    parser.add_argument(
        "--duration",
        type=float,
        default=None,
        help="Максимальное время слежки (сек). strace завершается по таймеру.",
    )
    args_parsed = parser.parse_args()

    if shutil.which("strace") is None:
        sys.exit("strace не найден в PATH. Установите strace и повторите.")

    command = [
        "strace",
        "-e",
        "trace=sendto,sendmsg,recvfrom,recvmsg",
        "-s",
        "128",
        "-xx",
    ]

    if args_parsed.follow_forks:
        command.append("-f")

    if args_parsed.duration is not None:
        # Опция -w (или -W в новых версиях strace) позволяет задать таймаут.
        command.extend(["-w", str(args_parsed.duration)])

    command.extend(["-p", str(args_parsed.pid)])

    print("Выполняю:", " ".join(command))
    try:
        subprocess.run(command, check=True)
    except subprocess.CalledProcessError as exc:
        sys.exit(exc.returncode)


if __name__ == "__main__":
    main()

