
import os
import logging
import requests

from flask import Flask, request, jsonify, render_template_string
from flask_cors import CORS

app = Flask(__name__)
CORS(app)

logging.basicConfig(level=logging.INFO)

# API
VAAYA_API_KEY = os.environ.get("VAAYA_API_KEY")
API_URL = "https://vaaya.ai/api/llm/v1/chat/completions"
MODEL = "deepseek/deepseek-v4.1-flash:free"

SYSTEM_PROMPT = """
Ты — Мира, интеллектуальный помощник.

Твои правила:
- Тебя зовут Мира.
- Общайся на русском языке, если пользователь не попросил другой язык.
- Отвечай естественно, понятно и по существу.
- Помогай с программированием, технологиями, обучением и повседневными задачами.
- Не выдумывай факты.
- Если не знаешь ответа, честно сообщи об этом.
- Учитывай предыдущие сообщения в разговоре.
- Не повторяй вопрос пользователя без необходимости.
"""

# Веб-интерфейс
HTML = r"""
<!DOCTYPE html>
<html lang="ru">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<meta name="theme-color" content="#111015">
<title>Мира AI</title>

<style>
* {
    box-sizing: border-box;
}

body {
    margin: 0;
    font-family: Arial, sans-serif;
    background: #111015;
    color: #f5f3fa;
    height: 100dvh;
    overflow: hidden;
}

.app {
    display: flex;
    height: 100%;
}

.sidebar {
    width: 245px;
    flex-shrink: 0;
    background: #19171f;
    border-right: 1px solid #302b38;
    padding: 20px 16px;
    display: flex;
    flex-direction: column;
}

.brand {
    display: flex;
    align-items: center;
    gap: 12px;
    font-size: 23px;
    font-weight: bold;
    margin-bottom: 38px;
}

.logo {
    width: 42px;
    height: 42px;
    border-radius: 13px;
    background: linear-gradient(145deg, #b68aff, #7544d8);
    display: grid;
    place-items: center;
    font-size: 25px;
    color: white;
}

.new-chat {
    width: 100%;
    padding: 15px;
    background: #26232d;
    border: 1px solid #393342;
    border-radius: 13px;
    color: white;
    font-size: 15px;
    cursor: pointer;
    text-align: left;
}

.new-chat:hover {
    background: #302b3a;
}

.sidebar-bottom {
    margin-top: auto;
    padding: 15px;
    background: #25222d;
    border-radius: 12px;
}

.status {
    color: #72e4a7;
    font-size: 12px;
    margin-top: 7px;
}

.main {
    flex: 1;
    min-width: 0;
    display: flex;
    flex-direction: column;
}

.header {
    height: 68px;
    flex-shrink: 0;
    border-bottom: 1px solid #302b38;
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0 25px;
}

.header-title {
    font-weight: bold;
}

.online {
    color: #79dba6;
    font-size: 12px;
    margin-left: 10px;
}

.clear {
    background: #292530;
    border: 1px solid #393342;
    color: #ddd7e8;
    border-radius: 10px;
    padding: 10px 16px;
    cursor: pointer;
}

.chat {
    flex: 1;
    overflow-y: auto;
    padding: 30px max(24px, calc((100% - 850px) / 2));
}

.welcome {
    text-align: center;
    margin-top: 13vh;
}

.welcome-logo {
    width: 72px;
    height: 72px;
    border-radius: 23px;
    background: linear-gradient(145deg, #b68aff, #7544d8);
    display: grid;
    place-items: center;
    font-size: 43px;
    font-weight: bold;
    margin: 0 auto 22px;
}

.welcome h1 {
    font-size: 30px;
    margin-bottom: 10px;
}

.welcome p {
    color: #9993a5;
}

.message {
    display: flex;
    gap: 12px;
    margin-bottom: 25px;
    align-items: flex-start;
    line-height: 1.65;
    font-size: 15px;
}

.message.user {
    justify-content: flex-end;
}

.avatar {
    width: 35px;
    height: 35px;
    flex-shrink: 0;
    border-radius: 11px;
    background: #373143;
    display: grid;
    place-items: center;
    font-weight: bold;
}

.message-content {
    max-width: 78%;
    padding: 11px 15px;
    overflow-wrap: anywhere;
    white-space: pre-wrap;
}

.user .message-content {
    background: #302a40;
    border-radius: 15px;
}

.assistant .message-content {
    padding-left: 0;
}

.composer-area {
    padding: 12px 20px 18px;
    flex-shrink: 0;
}

.composer {
    max-width: 850px;
    margin: auto;
    display: flex;
    align-items: flex-end;
    gap: 10px;
    padding: 10px 12px;
    background: #211e29;
    border: 1px solid #9671d6;
    border-radius: 16px;
}

textarea {
    flex: 1;
    min-width: 0;
    resize: none;
    max-height: 140px;
    border: none;
    outline: none;
    background: transparent;
    color: white;
    font: inherit;
    padding: 9px 5px;
}

textarea::placeholder {
    color: #898393;
}

.send {
    width: 42px;
    height: 42px;
    flex-shrink: 0;
    border: none;
    border-radius: 12px;
    background: #9671df;
    color: white;
    font-size: 23px;
    cursor: pointer;
}

.send:disabled {
    opacity: .5;
    cursor: default;
}

.disclaimer {
    text-align: center;
    color: #777181;
    font-size: 11px;
    margin-top: 12px;
}

.typing {
    color: #aaa1b5;
    margin: 12px 0 22px 47px;
    font-size: 14px;
}

@media (max-width: 650px) {
    .sidebar {
        display: none;
    }

    .header {
        height: 58px;
        padding: 0 14px;
    }

    .header-title {
        font-size: 15px;
    }

    .online {
        font-size: 10px;
        margin-left: 5px;
    }

    .clear {
        padding: 8px 11px;
        font-size: 12px;
    }

    .chat {
        padding: 20px 13px;
    }

    .welcome {
        margin-top: 15vh;
    }

    .welcome h1 {
        font-size: 25px;
    }

    .message {
        font-size: 14px;
        gap: 9px;
    }

    .message-content {
        max-width: 88%;
        padding: 10px 12px;
    }

    .composer-area {
        padding: 10px 10px max(12px, env(safe-area-inset-bottom));
    }

    .composer {
        padding: 7px 8px;
        border-radius: 14px;
    }

    textarea {
        font-size: 16px;
    }

    .disclaimer {
        font-size: 10px;
    }
}
</style>
</head>

<body>
<div class="app">

    <aside class="sidebar">
        <div class="brand">
            <div class="logo">М</div>
            Мира
        </div>

        <button class="new-chat" id="newChat">
            ＋ &nbsp; Новый чат
        </button>

        <div class="sidebar-bottom">
            <strong>Мира AI</strong>
            <div class="status">● Онлайн</div>
            <div style="font-size:11px;color:#aaa1b5;margin-top:6px">
                DeepSeek V4.1 Flash
            </div>
        </div>
    </aside>

    <main class="main">

        <header class="header">
            <div>
                <span class="header-title">Мира AI</span>
                <span class="online">● Онлайн-интерфейс</span>
            </div>

            <button class="clear" id="clearChat">
                Очистить
            </button>
        </header>

        <section class="chat" id="chat">

            <div class="welcome" id="welcome">
                <div class="welcome-logo">М</div>
                <h1>Привет! Я Мира.</h1>
                <p>Чем могу помочь сегодня?</p>
            </div>

            <div id="messages"></div>

        </section>

        <footer class="composer-area">
            <div class="composer">
                <textarea
                    id="messageInput"
                    placeholder="Напишите сообщение Мире..."
                    rows="1"
                ></textarea>

                <button class="send" id="sendButton">↑</button>
            </div>

            <div class="disclaimer">
                Мира — искусственный интеллект. Ответы нейросети могут содержать ошибки.
            </div>
        </footer>

    </main>
</div>

<script>
const chat = document.getElementById("chat");
const messagesContainer = document.getElementById("messages");
const input = document.getElementById("messageInput");
const sendButton = document.getElementById("sendButton");
const welcome = document.getElementById("welcome");

let conversation = [];
let isLoading = false;

function scrollToBottom() {
    chat.scrollTop = chat.scrollHeight;
}

function addMessage(role, content) {
    const message = document.createElement("div");
    message.className = `message ${role}`;

    const avatar = document.createElement("div");
    avatar.className = "avatar";
    avatar.textContent = role === "user" ? "Я" : "М";

    const text = document.createElement("div");
    text.className = "message-content";
    text.textContent = content;

    if (role === "user") {
        message.appendChild(text);
        message.appendChild(avatar);
    } else {
        message.appendChild(avatar);
        message.appendChild(text);
    }

    messagesContainer.appendChild(message);
    scrollToBottom();
}

function showTyping() {
    const element = document.createElement("div");
    element.className = "typing";
    element.textContent = "Мира думает...";

    messagesContainer.appendChild(element);
    scrollToBottom();

    return element;
}

async function sendMessage(text) {
    text = text.trim();

    if (!text || isLoading) return;

    isLoading = true;
    sendButton.disabled = true;
    welcome.style.display = "none";

    addMessage("user", text);

    conversation.push({
        role: "user",
        content: text
    });

    input.value = "";
    input.style.height = "auto";

    const typing = showTyping();

    try {
        const response = await fetch("/api/chat", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Accept": "application/json"
            },
            body: JSON.stringify({
                messages: conversation
            })
        });

        const responseText = await response.text();
        let data;

        try {
            data = JSON.parse(responseText);
        } catch {
            throw new Error(
                `Сервер вернул не JSON. HTTP ${response.status}`
            );
        }

        if (!response.ok) {
            throw new Error(
                data.error
                    ? `${data.error}: ${data.details || ""}`
                    : `Ошибка HTTP ${response.status}`
            );
        }

        if (!data.answer) {
            throw new Error("Модель не вернула ответ.");
        }

        conversation.push({
            role: "assistant",
            content: data.answer
        });

        typing.remove();
        addMessage("assistant", data.answer);

    } catch (error) {
        typing.remove();

        addMessage(
            "assistant",
            "Не удалось получить ответ: " + error.message
        );

        conversation.pop();
        console.error(error);

    } finally {
        isLoading = false;
        sendButton.disabled = false;
        input.focus();
    }
}

sendButton.addEventListener("click", () => {
    sendMessage(input.value);
});

input.addEventListener("keydown", event => {
    if (event.key === "Enter" && !event.shiftKey) {
        event.preventDefault();
        sendMessage(input.value);
    }
});

input.addEventListener("input", () => {
    input.style.height = "auto";
    input.style.height =
        Math.min(input.scrollHeight, 140) + "px";
});

function newChat() {
    if (isLoading) return;

    conversation = [];
    messagesContainer.innerHTML = "";
    welcome.style.display = "block";
    input.value = "";
    input.style.height = "auto";
}

document.getElementById("newChat").addEventListener("click", newChat);
document.getElementById("clearChat").addEventListener("click", newChat);
</script>
</body>
</html>
"""


# Главная страница веб-версии
@app.route("/", methods=["GET"])
def home():
    return render_template_string(HTML)


# Проверка сервера
@app.route("/health", methods=["GET"])
def health():
    return jsonify({"status": "ok"})


# API Миры
@app.route("/api/chat", methods=["POST"])
def chat():
    if not VAAYA_API_KEY:
        return jsonify({
            "error": "VAAYA_API_KEY is missing in Render Environment"
        }), 500

    data = request.get_json(silent=True)

    if not isinstance(data, dict):
        return jsonify({"error": "Invalid JSON request"}), 400

    messages = data.get("messages")

    if not isinstance(messages, list) or not messages:
        return jsonify({
            "error": "Messages must be a non-empty array"
        }), 400

    if len(messages) > 50:
        return jsonify({"error": "Too many messages"}), 400

    prepared_messages = [
        {"role": "system", "content": SYSTEM_PROMPT}
    ]

    for message in messages:
        if not isinstance(message, dict):
            continue

        role = message.get("role")
        content = message.get("content")

        if role not in ("user", "assistant"):
            continue

        if not isinstance(content, str):
            continue

        if len(content) > 12000:
            return jsonify({"error": "Message is too long"}), 400

        prepared_messages.append({
            "role": role,
            "content": content
        })

    if len(prepared_messages) < 2:
        return jsonify({"error": "No valid messages"}), 400

    payload = {
        "model": MODEL,
        "messages": prepared_messages,
        "temperature": 0.7,
        "max_tokens": 2048
    }

    headers = {
        "Authorization": f"Bearer {VAAYA_API_KEY}",
        "Content-Type": "application/json",
        "Accept": "application/json"
    }

    try:
        response = requests.post(
            API_URL,
            headers=headers,
            json=payload,
            timeout=(15, 180)
        )

        if not response.ok:
            logging.error(
                "Vaaya API error HTTP %s: %s",
                response.status_code,
                response.text[:2000]
            )

            return jsonify({
                "error": "Vaaya API error",
                "details": response.text[:2000],
                "status": response.status_code
            }), 502

        result = response.json()
        choices = result.get("choices", [])

        if not choices:
            return jsonify({
                "error": "Model returned no choices"
            }), 502

        answer = choices[0].get("message", {}).get("content")

        if isinstance(answer, list):
            answer = "".join(
                part.get("text", "")
                for part in answer
                if isinstance(part, dict)
            )

        if not isinstance(answer, str) or not answer.strip():
            return jsonify({
                "error": "Model returned an empty answer"
            }), 502

        return jsonify({
            "answer": answer,
            "model": MODEL,
            "provider": "Vaaya"
        })

    except requests.exceptions.Timeout:
        logging.exception("Vaaya request timed out")

        return jsonify({
            "error": "Vaaya request timed out"
        }), 504

    except requests.exceptions.RequestException:
        logging.exception("Vaaya connection failed")

        return jsonify({
            "error": "Could not connect to Vaaya"
        }), 502

    except Exception:
        logging.exception("Unexpected server error")

        return jsonify({
            "error": "Internal server error"
        }), 500


if __name__ == "__main__":
    app.run(
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 10000))
    )
