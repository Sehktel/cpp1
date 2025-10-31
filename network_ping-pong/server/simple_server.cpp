/**
 * Простой Ping-Pong TCP сервер для Linux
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

const int PORT = 8080;
const int BUFFER_SIZE = 1024;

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
    std::cout << "=== Простой Ping-Pong сервер ===" << std::endl;
    
    // 1. Создание сокета
    // socket(семейство_адресов, тип_сокета, протокол)
    int serverSocket = socket(AF_INET,        // IPv4 адреса
                              SOCK_STREAM,     // TCP (потоковый)
                              0);              // Автовыбор протокола
    if (serverSocket < 0) {
        std::cerr << "Ошибка создания сокета" << std::endl;
        return 1;
    }
    std::cout << "Сокет создан" << std::endl;

    int opt = 1;
    if (setsockopt(serverSocket, SOL_SOCKET, SO_REUSEADDR, &opt, sizeof(opt)) < 0) {
        std::cerr << "Не удалось установить SO_REUSEADDR" << std::endl;
        close(serverSocket);
        return 1;
    }
    
    // 2. Настройка адреса сервера
    sockaddr_in serverAddr;                    // Структура адреса IPv4
    memset(&serverAddr, 0, sizeof(serverAddr)); // Обнуление структуры
    serverAddr.sin_family = AF_INET;           // Семейство IPv4
    serverAddr.sin_addr.s_addr = INADDR_ANY;   // Все интерфейсы (0.0.0.0)
    serverAddr.sin_port = htons(PORT);         // Порт (host to network short)
    
    // 3. Привязка сокета к адресу
    // bind(сокет, адрес, размер_адреса)
    if (bind(serverSocket,                    // Серверный сокет
             (sockaddr*)&serverAddr,          // Адрес для привязки
             sizeof(serverAddr))              // Размер структуры адреса
             < 0) {
        std::cerr << "Ошибка bind" << std::endl;
        close(serverSocket);
        return 1;
    }
    std::cout << "Сокет привязан к порту " << PORT << std::endl;
    
    // 4. Перевод в режим прослушивания
    // listen(сокет, размер_очереди)
    if (listen(serverSocket,                  // Серверный сокет
               3)                             // Размер очереди ожидающих соединений
                < 0) {
        std::cerr << "Ошибка listen" << std::endl;
        close(serverSocket);
        return 1;
    }
    std::cout << "Сервер слушает порт " << PORT << "..." << std::endl;
    
    // 5. Принятие подключения
    // accept(сокет, адрес_клиента, размер_адреса)
    std::cout << "Ожидание подключения клиента..." << std::endl;
    sockaddr_in clientAddr;                   // Структура адреса клиента
    socklen_t clientAddrSize = sizeof(clientAddr); // Размер структуры
    int clientSocket = accept(serverSocket,    // Серверный сокет
                              (sockaddr*)&clientAddr, // Адрес клиента
                              &clientAddrSize); // Размер структуры (указатель!)
    
    if (clientSocket < 0) {
        std::cerr << "Ошибка accept" << std::endl;
        close(serverSocket);
        return 1;
    }
    
    // Преобразование IP адреса клиента в строку
    // inet_ntop(семейство, адрес, буфер, размер_буфера)
    char clientIP[INET_ADDRSTRLEN];           // Буфер для IP строки
    inet_ntop(AF_INET,                        // IPv4
              &clientAddr.sin_addr,          // Бинарный адрес
              clientIP,                       // Буфер для строки
              INET_ADDRSTRLEN);              // Размер буфера
    std::cout << "Клиент подключен: " << clientIP << std::endl;
    
    // 6. Обработка сообщений
    while (true) {
        std::string message;
        if (!receiveMessage(clientSocket, message)) {
            std::cout << "Клиент отключился" << std::endl;
            break;
        }
        std::cout << "Получено: " << message << std::endl;
        
        // Проверка команды выхода
        if (message == "exit") {
            std::cout << "Получена команда выхода" << std::endl;
            break;
        }
        
        // Формирование ответа
        std::string response;
        if (message == "ping") {
            response = "pong";
        } else {
            response = "Неизвестная команда";
        }
        
        // Отправка ответа
        // send(сокет, данные, размер_данных, флаги)
        std::cout << "Отправка: " << response << std::endl;
        if (!sendMessage(clientSocket, response)) {
            std::cerr << "Ошибка при отправке ответа" << std::endl;
            break;
        }
    }
    
    // 7. Закрытие соединений
    // close(файловый_дескриптор)
    close(clientSocket);                      // Закрытие клиентского сокета
    close(serverSocket);                      // Закрытие серверного сокета
    std::cout << "Сервер завершил работу" << std::endl;
    
    return 0;
}
