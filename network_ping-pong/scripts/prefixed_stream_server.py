#!/usr/bin/env python3
"""Сервер с length-prefixed протоколом для сравнения с наивным подходом."""

from __future__ import annotations

import argparse
import socket
import struct
from typing import Optional


def parse_args() -> argparse.Namespace:
    """Парсинг аргументов командной строки."""

    parser = argparse.ArgumentParser(
        description=(
            "Читает TCP-поток с заголовком длины и показывает, что границы"
            " сообщений контролируются приложением."
        )
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Адрес bind; по умолчанию localhost.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=9001,
        help="Порт TCP для демо с length-prefixed подходом.",
    )
    return parser.parse_args()


def recv_exact(sock: socket.socket, size: int) -> Optional[bytes]:
    """Читает ровно size байтов или возвращает None при EOF."""

    buffer = bytearray()
    while len(buffer) < size:
        chunk = sock.recv(size - len(buffer))
        if not chunk:
            return None
        buffer.extend(chunk)
    return bytes(buffer)


def run_server(host: str, port: int) -> None:
    """Запускает сервер и выводит расшифрованные сообщения."""

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_sock:
        server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_sock.bind((host, port))
        server_sock.listen(1)
        print(
            f"Length-prefixed сервер слушает {host}:{port}."
            " Подключите клиента, который шлёт <len><payload>."
        )

        conn, addr = server_sock.accept()
        with conn:
            print(f"Подключение от {addr!r}. Жду заголовки длины...")

            msg_index = 0
            while True:
                header = recv_exact(conn, 4)
                if header is None:
                    print("Получен EOF до длины. Завершение.")
                    break

                (length,) = struct.unpack("!I", header)
                payload = recv_exact(conn, length)
                if payload is None:
                    print(
                        "Клиент оборвал соединение посреди payload."
                        " Дальше читать бессмысленно."
                    )
                    break

                msg_index += 1
                text = payload.decode("utf-8", errors="replace")
                print(
                    f"#{msg_index:02d}: длина={length} байт, текст={text!r}" 
                    f" (HEX={' '.join(f'{b:02x}' for b in payload)})"
                )

            print("Сессия завершена.")


def main() -> None:
    """CLI-вход."""

    args = parse_args()
    try:
        run_server(args.host, args.port)
    except KeyboardInterrupt:
        print("\nОстановка по Ctrl+C")


if __name__ == "__main__":
    main()

