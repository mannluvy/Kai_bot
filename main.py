import os
import json
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
from groq import Groq

# ================= KEYS (CLOUD ENV) =================
TELEGRAM_TOKEN = os.getenv("7984854896:AAFVoYpRHCM71jBtD0xNcXPk9vfMwAOkeE0")
GROQ_API_KEY = os.getenv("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")

client = Groq(api_key=GROQ_API_KEY)

# ================= MEMORY =================
MEMORY_FILE = "memory.json"

def load_memory():
    if os.path.exists(MEMORY_FILE):
        try:
            return json.load(open(MEMORY_FILE))
        except:
            return {}
    return {}

def save_memory(data):
    with open(MEMORY_FILE, "w") as f:
        json.dump(data, f)

memory = load_memory()

def get_mem(uid):
    return memory.get(str(uid), [])

def update_mem(uid, u, k):
    memory.setdefault(str(uid), [])
    memory[str(uid)].append({"u": u, "k": k})
    memory[str(uid)] = memory[str(uid)][-10:]
    save_memory(memory)

# ================= AI =================
def ask_ai(messages):
    res = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        messages=messages
    )
    return res.choices[0].message.content

# ================= BOT =================
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("🤖 Kai Cloud is online")

async def chat(update: Update, context: ContextTypes.DEFAULT_TYPE):
    uid = update.message.from_user.id
    text = update.message.text

    history = ""
    for m in get_mem(uid):
        history += f"User: {m['u']}\nKai: {m['k']}\n"

    reply = ask_ai([
        {"role": "system", "content": "You are Kai, a stable cloud AI assistant."},
        {"role": "user", "content": history + text}
    ])

    update_mem(uid, text, reply)
    await update.message.reply_text(reply)

def main():
    app = Application.builder().token(TELEGRAM_TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, chat))

    print("🚀 Kai running...")
    app.run_polling()

if __name__ == "__main__":
    main()