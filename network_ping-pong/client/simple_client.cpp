/**
 * Простой Ping-Pong TCP клиент для Linux
 * Упрощенная версия для демонстрации на доске
 */

#include <iostream>
#include <string>
#include <cstring>
#include <cstdint>
#include <sys/socket.h>
#include <netinet/in.h>
#include <arpa/inet.h>
#include <unistd.h>

const char* SERVER_IP = "127.0.0.1";  // localhost
const int SERVER_PORT = 8080;
const int BUFFER_SIZE = 1024;

// Helper functions для гарантированной отправки/получения
bool sendAll(int socket, const void* data, size_t length) {
    const uint8_t* buffer = static_cast<const uint8_t*>(data);
    size_t totalSent = 0;

    while (totalSent < length) {
        ssize_t sent = send(socket, buffer + totalSent, length - totalSent, 0);
        if (sent <= 0) {
            return false;
        }
        totalSent += static_cast<size_t>(sent);
    }

    return true;
}

bool receiveAll(int socket, void* data, size_t length) {
    uint8_t* buffer = static_cast<uint8_t*>(data);
    size_t totalReceived = 0;

    while (totalReceived < length) {
        ssize_t received = recv(socket, buffer + totalReceived, length - totalReceived, 0);
        if (received <= 0) {
            return false;
        }
        totalReceived += static_cast<size_t>(received);
    }

    return true;
}

bool sendMessage(int socket, const std::string& message) {
    uint32_t length = static_cast<uint32_t>(message.size());
    uint32_t networkLength = htonl(length);

    if (!sendAll(socket, &networkLength, sizeof(networkLength))) {
        return false;
    }

    if (!message.empty() && !sendAll(socket, message.data(), message.size())) {
        return false;
    }

    return true;
}

bool receiveMessage(int socket, std::string& outMessage) {
    uint32_t networkLength = 0;
    if (!receiveAll(socket, &networkLength, sizeof(networkLength))) {
        return false;
    }

    uint32_t length = ntohl(networkLength);
    if (length > static_cast<uint32_t>(BUFFER_SIZE)) {
        std::cerr << "Получено сообщение слишком большого размера" << std::endl;
        return false;
    }

    outMessage.resize(length);
    if (length > 0 && !receiveAll(socket, &outMessage[0], length)) {
        return false;
    }

    return true;
}

int main() {
    std::cout << "=== Простой Ping-Pong клиент ===" << std::endl;
    
    // 1. Создание сокета
    // socket(семейство_адресов, тип_сокета, протокол)
    int clientSocket = socket(AF_INET,        // IPv4 адреса
                              SOCK_STREAM,     // TCP (потоковый)
                              0);              // Автовыбор протокола
    if (clientSocket < 0) {
        std::cerr << "Ошибка создания сокета" << std::endl;
        return 1;
    }
    std::cout << "Сокет создан" << std::endl;
    
    // 2. Настройка адреса сервера
    sockaddr_in serverAddr;                    // Структура адреса IPv4
    memset(&serverAddr, 0, sizeof(serverAddr)); // Обнуление структуры
    serverAddr.sin_family = AF_INET;           // Семейство IPv4
    serverAddr.sin_port = htons(SERVER_PORT);  // Порт (host to network short)
    inet_pton(AF_INET, SERVER_IP, &serverAddr.sin_addr); // IP в бинарный формат
    
    // 3. Подключение к серверу
    // connect(сокет, адрес_сервера, размер_адреса)
    std::cout << "Подключение к серверу..." << std::endl;
    if (connect(clientSocket,                    // Наш сокет
                (sockaddr*)&serverAddr,          // Адрес сервера (приведение типа)
                sizeof(serverAddr))              // Размер структуры адреса
                < 0) {
        std::cerr << "Ошибка подключения к серверу" << std::endl;
        close(clientSocket);
        return 1;
    }
    std::cout << "Подключено к серверу!" << std::endl;
    
    // 4. Отправка ping сообщений
    for (int i = 1; i <= 3; i++) {
        std::string message = "ping";

        std::cout << "Отправка: " << message << std::endl;
        if (!sendMessage(clientSocket, message)) {
            std::cerr << "Ошибка при отправке данных" << std::endl;
            break;
        }

        std::string response;
        if (!receiveMessage(clientSocket, response)) {
            std::cerr << "Ошибка при получении ответа" << std::endl;
            break;
        }

        std::cout << "Получено: " << response << std::endl;
        
        std::cout << "---" << std::endl;
    }
    
    // 5. Завершение
    // send(сокет, данные, размер_данных, флаги)
    std::cout << "Отправка команды завершения..." << std::endl;
    if (!sendMessage(clientSocket, "exit")) {
        std::cerr << "Не удалось отправить команду завершения" << std::endl;
    }
    
    // 6. Закрытие сокета
    // close(файловый_дескриптор)
    close(clientSocket);                  // Закрытие сокета
    std::cout << "Соединение закрыто" << std::endl;
    
    return 0;
}
