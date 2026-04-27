import os
import telebot
from flask import Flask
from openai import OpenAI
from threading import Thread

# 1. Load Environment Variables
BOT_TOKEN = os.environ.get('BOT_TOKEN')
HF_TOKEN = os.environ.get('HF_TOKEN')

# 2. Initialize Clients
bot = telebot.TeleBot(BOT_TOKEN)
flask_app = Flask(__name__)

# Initialize OpenAI client to point to Hugging Face router
ai_client = OpenAI(
    base_url="https://router.huggingface.co/v1",
    api_key=HF_TOKEN
)

# 3. Flask Route (To keep Render happy)
@flask_app.route('/')
def index():
    return "Bot is running!"

def run_flask():
    flask_app.run(host="0.0.0.0", port=8080)

# 4. Telegram Bot Logic
@bot.message_handler(commands=['start', 'help'])
def send_welcome(message):
    bot.reply_to(message, "Hello! I am an AI powered by DeepSeek via Hugging Face. How can I help you today?")

@bot.message_handler(func=lambda message: True)
def chat_with_ai(message):
    try:
        # Show "typing..." status in Telegram
        bot.send_chat_action(message.chat.id, 'typing')

        # Call Hugging Face API
        chat_completion = ai_client.chat.completions.create(
            model="deepseek-ai/DeepSeek-V4-Pro:novita",
            messages=[
                {"role": "user", "content": message.text}
            ],
            stream=False
        )

        # Get response content
        ai_response = chat_completion.choices[0].message.content
        
        # Send reply back to Telegram
        bot.reply_to(message, ai_response)

    except Exception as e:
        print(f"Error: {e}")
        bot.reply_to(message, "Check your HF_TOKEN or API quota. I couldn't process that.")

# 5. Start the Bot and Server
if __name__ == "__main__":
    # Run Flask in a separate thread
    t = Thread(target=run_flask)
    t.start()
    
    # Run Telegram Bot polling
    print("Bot is starting...")
    bot.infinity_polling()
