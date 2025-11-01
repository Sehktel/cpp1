#!/usr/bin/env python3
"""Клиент для length-prefixed сервера: показывает корректные границы сообщений."""

from __future__ import annotations

import argparse
import socket
import struct
import time
from typing import Iterable


def parse_args() -> argparse.Namespace:
    """Парсинг аргументов командной строки."""

    parser = argparse.ArgumentParser(
        description=(
            "Отправляет сообщения с 4-байтовым префиксом длины,"
            " демонстрируя надёжный разбор на стороне сервера."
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
        default=9001,
        help="Порт length-prefixed сервера.",
    )
    parser.add_argument(
        "--pause",
        type=float,
        default=0.05,
        help="Пауза между сообщениями, чтобы хорошо видно было вывод.",
    )
    return parser.parse_args()


def send_message(sock: socket.socket, text: str) -> None:
    """Сериализует текст с префиксом длины и отправляет его."""

    payload = text.encode("utf-8")
    header = struct.pack("!I", len(payload))
    print(
        f"→ sendall: len={len(payload)} bytes, text={text!r}"
        f" (HEX={' '.join(f'{b:02x}' for b in payload)})"
    )
    sock.sendall(header + payload)


def run_client(host: str, port: int, pause: float) -> None:
    """Подключается к серверу и отправляет набор сообщений."""

    sequence: Iterable[str] = [
        "ping",
        "ping_size",
        "po",
        "ng",
        "ping_serv",
        "exit",
    ]

    with socket.create_connection((host, port)) as sock:
        print(f"Подключился к {host}:{port} (length-prefixed режим)")
        for text in sequence:
            send_message(sock, text)
            time.sleep(max(pause, 0.01))
        print("Все сообщения отправлены. Закрываем соединение.")


def main() -> None:
    """CLI-вход."""

    args = parse_args()
    try:
        run_client(args.host, args.port, args.pause)
    except KeyboardInterrupt:
        print("\nОстановка по Ctrl+C")


if __name__ == "__main__":
    main()

