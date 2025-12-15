class ChatApp {
    constructor() {
        this.ws = null;
        this.messageInput = document.getElementById('message-input');
        this.sendButton = document.getElementById('send-button');
        this.chatMessages = document.getElementById('chat-messages');
        this.statusIndicator = document.getElementById('status-indicator');
        this.statusText = document.getElementById('status-text');
        this.buttonText = document.getElementById('button-text');
        this.buttonLoader = document.getElementById('button-loader');
        this.isWaitingForResponse = false;

        this.init();
    }

    init() {
        this.connectWebSocket();
        this.setupEventListeners();
    }

    connectWebSocket() {
        const wsUrl = 'ws://localhost:8080/ws';
        this.updateStatus('connecting', 'Подключение...');

        try {
            this.ws = new WebSocket(wsUrl);

            this.ws.onopen = () => {
                console.log('WebSocket подключен');
                this.updateStatus('connected', 'Подключено');
                this.sendButton.disabled = false;
            };

            this.ws.onmessage = (event) => {
                console.log('Получено сообщение:', event.data);
                this.handleIncomingMessage(event.data);
            };

            this.ws.onerror = (error) => {
                console.error('WebSocket ошибка:', error);
                this.updateStatus('disconnected', 'Ошибка подключения');
            };

            this.ws.onclose = () => {
                console.log('WebSocket отключен');
                this.updateStatus('disconnected', 'Отключено');
                this.sendButton.disabled = true;

                // Попытка переподключения через 3 секунды
                setTimeout(() => {
                    console.log('Попытка переподключения...');
                    this.connectWebSocket();
                }, 3000);
            };
        } catch (error) {
            console.error('Ошибка создания WebSocket:', error);
            this.updateStatus('disconnected', 'Ошибка');
        }
    }

    setupEventListeners() {
        this.sendButton.addEventListener('click', () => this.sendMessage());

        this.messageInput.addEventListener('keypress', (e) => {
            if (e.key === 'Enter' && !e.shiftKey) {
                e.preventDefault();
                this.sendMessage();
            }
        });
    }

    updateStatus(status, text) {
        this.statusIndicator.className = `status-indicator ${status}`;
        this.statusText.textContent = text;
    }

    sendMessage() {
        const message = this.messageInput.value.trim();

        if (!message || this.isWaitingForResponse) {
            return;
        }

        if (this.ws.readyState !== WebSocket.OPEN) {
            this.showError('Нет подключения к серверу');
            return;
        }

        // Добавляем сообщение пользователя в чат
        this.addMessage('user', message);

        // Отправляем сообщение на сервер
        this.ws.send(JSON.stringify({
            type: 'message',
            content: message
        }));

        // Очищаем поле ввода
        this.messageInput.value = '';

        // Показываем индикатор набора текста
        this.showTypingIndicator();
        this.setWaitingState(true);
    }

    handleIncomingMessage(data) {
        try {
            const message = JSON.parse(data);

            // Убираем индикатор набора текста
            this.removeTypingIndicator();

            if (message.type === 'response') {
                this.addMessage('ai', message.content);
                this.setWaitingState(false);
            } else if (message.type === 'error') {
                this.showError(message.content);
                this.setWaitingState(false);
            }
        } catch (error) {
            console.error('Ошибка парсинга сообщения:', error);
            this.removeTypingIndicator();
            this.setWaitingState(false);
        }
    }

    addMessage(sender, content) {
        const messageDiv = document.createElement('div');
        messageDiv.className = `message ${sender}-message`;

        const contentDiv = document.createElement('div');
        contentDiv.className = 'message-content';

        const label = sender === 'user' ? 'Вы' : 'AI';
        contentDiv.innerHTML = `<strong>${label}:</strong> ${this.escapeHtml(content)}`;

        messageDiv.appendChild(contentDiv);
        this.chatMessages.appendChild(messageDiv);

        // Прокрутка вниз
        this.scrollToBottom();
    }

    showTypingIndicator() {
        const existingIndicator = document.querySelector('.typing-indicator');
        if (existingIndicator) {
            return;
        }

        const indicatorDiv = document.createElement('div');
        indicatorDiv.className = 'message ai-message';
        indicatorDiv.id = 'typing-indicator';

        const typingDiv = document.createElement('div');
        typingDiv.className = 'typing-indicator';
        typingDiv.innerHTML = '<span></span><span></span><span></span>';

        indicatorDiv.appendChild(typingDiv);
        this.chatMessages.appendChild(indicatorDiv);

        this.scrollToBottom();
    }

    removeTypingIndicator() {
        const indicator = document.getElementById('typing-indicator');
        if (indicator) {
            indicator.remove();
        }
    }

    setWaitingState(isWaiting) {
        this.isWaitingForResponse = isWaiting;

        if (isWaiting) {
            this.buttonText.textContent = 'Ожидание...';
            this.buttonLoader.classList.remove('hidden');
            this.sendButton.disabled = true;
        } else {
            this.buttonText.textContent = 'Отправить';
            this.buttonLoader.classList.add('hidden');
            this.sendButton.disabled = false;
        }
    }

    showError(errorMessage) {
        const errorDiv = document.createElement('div');
        errorDiv.className = 'error-message';
        errorDiv.textContent = `Ошибка: ${errorMessage}`;

        this.chatMessages.appendChild(errorDiv);
        this.scrollToBottom();

        // Удаляем сообщение об ошибке через 5 секунд
        setTimeout(() => {
            errorDiv.remove();
        }, 5000);
    }

    escapeHtml(text) {
        const map = {
            '&': '&amp;',
            '<': '&lt;',
            '>': '&gt;',
            '"': '&quot;',
            "'": '&#039;'
        };
        return text.replace(/[&<>"']/g, (m) => map[m]);
    }

    scrollToBottom() {
        this.chatMessages.scrollTop = this.chatMessages.scrollHeight;
    }
}

// Инициализация приложения при загрузке страницы
document.addEventListener('DOMContentLoaded', () => {
    new ChatApp();
});
