#!/usr/bin/env python3
"""Демонстрационный клиент, который провоцирует склейку пакетов."""

from __future__ import annotations

import argparse
import socket
import time
from typing import Iterable, Sequence


def parse_args() -> argparse.Namespace:
    """Парсинг аргументов командной строки."""

    parser = argparse.ArgumentParser(
        description=(
            "Отправляет серию коротких payload в TCP, чтобы показать,"
            " что сервер получает их кусками произвольной длины."
        )
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Адрес сервера; по умолчанию localhost.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=9000,
        help="Порт TCP, на который подключаемся.",
    )
    parser.add_argument(
        "--delay",
        type=float,
        default=0.02,
        help="Интервал между sendall в одной фазе (в секундах).",
    )
    return parser.parse_args()


def send_phase(sock: socket.socket, parts: Sequence[bytes], pause: float) -> None:
    """Отправляет набор байтовых блоков подряд, логируя каждый шаг."""

    for index, payload in enumerate(parts, start=1):
        print(
            f"    ├─ sendall #{index}: {payload!r} (len={len(payload)})"
        )
        sock.sendall(payload)
        if pause:
            time.sleep(pause)


def run_client(host: str, port: int, delay: float) -> None:
    """Основная логика клиента."""

    phases: Iterable[tuple[str, Sequence[bytes], float]] = [
        ("Три коротких ping подряд", [b"ping", b"ping", b"ping"], 0.0),
        (
            "Создание хвоста ping_size",
            [b"ping", b"_size"],
            delay,
        ),
        (
            "Разбиение одного слова на части",
            [b"po", b"ng"],
            delay,
        ),
        (
            "Ещё один хвост для наглядности",
            [b"ping", b"_serv"],
            0.0,
        ),
        ("Команда выхода", [b"exit"], delay),
    ]

    with socket.create_connection((host, port)) as sock:
        print(f"Подключился к {host}:{port}")

        for title, parts, phase_delay in phases:
            print(f"→ Фаза: {title}")
            send_phase(sock, parts, phase_delay)
            # Небольшая пауза между фазами, чтобы сервер успел логировать.
            time.sleep(max(delay, 0.01))

        print("Завершил отправку и закрываю сокет.")


def main() -> None:
    """CLI-обёртка."""

    args = parse_args()
    try:
        run_client(args.host, args.port, args.delay)
    except KeyboardInterrupt:
        print("\nОстановка по Ctrl+C")


if __name__ == "__main__":
    main()

