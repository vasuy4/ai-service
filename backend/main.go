package main

import (
	"bytes"
	"encoding/json"
	"fmt"
	"io"
	"log"
	"net/http"
	"time"

	"github.com/gorilla/websocket"
)

const (
	pythonServiceURL = "http://localhost:5000/generate"
	writeWait        = 10 * time.Second
	pongWait         = 60 * time.Second
	pingPeriod       = (pongWait * 9) / 10
	maxMessageSize   = 512 * 1024
)

var upgrader = websocket.Upgrader{
	ReadBufferSize:  1024,
	WriteBufferSize: 1024,
	CheckOrigin: func(r *http.Request) bool {
		return true
	},
}

type Message struct {
	Type    string `json:"type"`
	Content string `json:"content"`
}

type AIRequest struct {
	Prompt string `json:"prompt"`
}

type AIResponse struct {
	Response string `json:"response"`
	Error    string `json:"error,omitempty"`
}

type Client struct {
	conn *websocket.Conn
	send chan []byte
}

func (c *Client) readPump() {
	defer func() {
		c.conn.Close()
	}()

	c.conn.SetReadDeadline(time.Now().Add(pongWait))
	c.conn.SetPongHandler(func(string) error {
		c.conn.SetReadDeadline(time.Now().Add(pongWait))
		return nil
	})

	for {
		_, message, err := c.conn.ReadMessage()
		if err != nil {
			if websocket.IsUnexpectedCloseError(err, websocket.CloseGoingAway, websocket.CloseAbnormalClosure) {
				log.Printf("Ошибка чтения WebSocket: %v", err)
			}
			break
		}

		var msg Message
		if err := json.Unmarshal(message, &msg); err != nil {
			log.Printf("Ошибка парсинга сообщения: %v", err)
			continue
		}

		if msg.Type == "message" {
			go c.handleUserMessage(msg.Content)
		}
	}
}

func (c *Client) writePump() {
	ticker := time.NewTicker(pingPeriod)
	defer func() {
		ticker.Stop()
		c.conn.Close()
	}()

	for {
		select {
		case message, ok := <-c.send:
			c.conn.SetWriteDeadline(time.Now().Add(writeWait))
			if !ok {
				c.conn.WriteMessage(websocket.CloseMessage, []byte{})
				return
			}

			w, err := c.conn.NextWriter(websocket.TextMessage)
			if err != nil {
				return
			}
			w.Write(message)

			if err := w.Close(); err != nil {
				return
			}

		case <-ticker.C:
			c.conn.SetWriteDeadline(time.Now().Add(writeWait))
			if err := c.conn.WriteMessage(websocket.PingMessage, nil); err != nil {
				return
			}
		}
	}
}

func (c *Client) handleUserMessage(userMessage string) {
	log.Printf("Получено сообщение от пользователя: %s", userMessage)

	aiResponse, err := c.getAIResponse(userMessage)
	if err != nil {
		log.Printf("Ошибка получения ответа от AI: %v", err)
		c.sendError("Не удалось получить ответ от AI модели: " + err.Error())
		return
	}

	c.sendResponse(aiResponse)
}

func (c *Client) getAIResponse(prompt string) (string, error) {
	reqBody := AIRequest{
		Prompt: prompt,
	}

	jsonData, err := json.Marshal(reqBody)
	if err != nil {
		return "", fmt.Errorf("ошибка сериализации запроса: %w", err)
	}

	resp, err := http.Post(pythonServiceURL, "application/json", bytes.NewBuffer(jsonData))
	if err != nil {
		return "", fmt.Errorf("ошибка отправки запроса к Python сервису: %w", err)
	}
	defer resp.Body.Close()

	if resp.StatusCode != http.StatusOK {
		body, _ := io.ReadAll(resp.Body)
		return "", fmt.Errorf("Python сервис вернул ошибку: %s (код: %d)", string(body), resp.StatusCode)
	}

	var aiResp AIResponse
	if err := json.NewDecoder(resp.Body).Decode(&aiResp); err != nil {
		return "", fmt.Errorf("ошибка парсинга ответа: %w", err)
	}

	if aiResp.Error != "" {
		return "", fmt.Errorf("AI модель вернула ошибку: %s", aiResp.Error)
	}

	return aiResp.Response, nil
}

func (c *Client) sendResponse(content string) {
	msg := Message{
		Type:    "response",
		Content: content,
	}

	jsonData, err := json.Marshal(msg)
	if err != nil {
		log.Printf("Ошибка сериализации ответа: %v", err)
		return
	}

	select {
	case c.send <- jsonData:
	default:
		log.Println("Канал отправки заполнен, сообщение потеряно")
	}
}

func (c *Client) sendError(errorMessage string) {
	msg := Message{
		Type:    "error",
		Content: errorMessage,
	}

	jsonData, err := json.Marshal(msg)
	if err != nil {
		log.Printf("Ошибка сериализации ошибки: %v", err)
		return
	}

	select {
	case c.send <- jsonData:
	default:
		log.Println("Канал отправки заполнен, сообщение потеряно")
	}
}

func handleWebSocket(w http.ResponseWriter, r *http.Request) {
	conn, err := upgrader.Upgrade(w, r, nil)
	if err != nil {
		log.Printf("Ошибка обновления до WebSocket: %v", err)
		return
	}

	client := &Client{
		conn: conn,
		send: make(chan []byte, 256),
	}

	go client.writePump()
	go client.readPump()

	log.Println("Новый клиент подключен")
}

func handleStatic(w http.ResponseWriter, r *http.Request) {
	if r.URL.Path == "/" {
		http.ServeFile(w, r, "../frontend/index.html")
		return
	}

	http.ServeFile(w, r, "../frontend"+r.URL.Path)
}

func healthCheck(w http.ResponseWriter, r *http.Request) {
	resp, err := http.Get(pythonServiceURL[:len(pythonServiceURL)-9] + "/health")
	if err != nil {
		w.WriteHeader(http.StatusServiceUnavailable)
		json.NewEncoder(w).Encode(map[string]string{
			"status":        "unhealthy",
			"python_service": "unavailable",
		})
		return
	}
	defer resp.Body.Close()

	w.Header().Set("Content-Type", "application/json")
	if resp.StatusCode == http.StatusOK {
		json.NewEncoder(w).Encode(map[string]string{
			"status":        "healthy",
			"python_service": "available",
		})
	} else {
		w.WriteHeader(http.StatusServiceUnavailable)
		json.NewEncoder(w).Encode(map[string]string{
			"status":        "unhealthy",
			"python_service": "error",
		})
	}
}

func main() {
	http.HandleFunc("/ws", handleWebSocket)
	http.HandleFunc("/health", healthCheck)
	http.HandleFunc("/", handleStatic)

	addr := ":8080"
	log.Printf("🚀 Сервер запущен на http://localhost%s", addr)
	log.Printf("📡 WebSocket доступен по ws://localhost%s/ws", addr)
	log.Printf("🔗 Python AI сервис: %s", pythonServiceURL)

	if err := http.ListenAndServe(addr, nil); err != nil {
		log.Fatal("Ошибка запуска сервера:", err)
	}
}
