#!/usr/bin/env python3
"""Наивный TCP-сервер, демонстрирующий склейку и разбиение сообщений."""

from __future__ import annotations

import argparse
import socket
from typing import Tuple


def parse_args() -> argparse.Namespace:
    """Парсинг аргументов командной строки."""

    parser = argparse.ArgumentParser(
        description=(
            "Показывает, как TCP-поток склеивает несколько send() и ломает"
            " границы сообщений при получении."
        )
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Адрес для bind; по умолчанию localhost.",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=9000,
        help="Порт TCP. Желательно отличный от боевого сервера.",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=8,
        help=(
            "Размер буфера recv. Поставьте 4, чтобы имитировать попытку"
            " читать строго по 4 байта."
        ),
    )
    return parser.parse_args()


def hexdump(data: bytes) -> str:
    """Возвращает строку с шестнадцатеричными байтами."""

    return " ".join(f"{byte:02x}" for byte in data)


def printable(data: bytes) -> str:
    """Возвращает видимую ASCII-витрину с заменой шумов."""

    return data.decode("ascii", errors="replace").replace("\n", "\\n")


def run_server(host: str, port: int, chunk_size: int) -> None:
    """Запускает сервер и печатает каждое чтение из сокета."""

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as server_sock:
        # Используем SO_REUSEADDR, чтобы совместить демонстрацию с частыми рестартами.
        server_sock.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        server_sock.bind((host, port))
        server_sock.listen(1)
        print(
            f"Слушаю {host}:{port}, chunk_size={chunk_size}."
            " Подключите демонстрационный клиент и наблюдайте длины recv()"
        )

        conn, addr = server_sock.accept()
        with conn:
            print(f"Подключение от {addr!r}. Начинаю чтение потока...")

            read_index = 0
            while True:
                # Намеренно пытаемся читать фиксированным куском, игнорируя протокол.
                data = conn.recv(chunk_size)
                if not data:
                    print("Поток закрыт клиентом.")
                    break

                read_index += 1
                hexline = hexdump(data)
                asciiline = printable(data)
                print(
                    f"#{read_index:02d}: recv вернул {len(data)} байт ->"
                    f" HEX[{hexline}] ASCII[{asciiline}]"
                )

            print("Сессия завершена.")


def main() -> None:
    """Точка входа CLI."""

    args = parse_args()
    try:
        run_server(args.host, args.port, args.chunk_size)
    except KeyboardInterrupt:
        print("\nОстановка по Ctrl+C")


if __name__ == "__main__":
    main()

