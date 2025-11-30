import telebot
import yt_dlp
import os
import tempfile

TOKEN = os.environ.get("TOKEN")  # Будет из Railway Environment Variable
bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start', 'help'])
def welcome(msg):
    bot.send_message(msg.chat.id, "Привет! Напиши название песни — и я пришлю mp3 🎵")

@bot.message_handler(content_types=['text'])
def send_song(message):
    query = message.text.strip()
    chat_id = message.chat.id

    bot.send_message(chat_id, f"🔎 Ищу песню: {query}")

    temp_file = os.path.join(tempfile.gettempdir(), "song.mp3")

    ydl_opts = {
        "format": "bestaudio/best",
        "noplaylist": True,
        "quiet": True,
        "outtmpl": temp_file.replace(".mp3", ".%(ext)s"),
        "postprocessors": [{
            "key": "FFmpegExtractAudio",
            "preferredcodec": "mp3",
            "preferredquality": "192",
        }],
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            ydl.download([f"ytsearch:{query}"])

        if os.path.exists(temp_file):
            with open(temp_file, "rb") as audio:
                bot.send_audio(chat_id, audio, caption=f"{query}.mp3")
            os.remove(temp_file)
        else:
            bot.send_message(chat_id, "Не удалось скачать песню 😕")

    except Exception as e:
        bot.send_message(chat_id, f"⚠️ Ошибка: {e}")

print("Бот запущен...")
bot.infinity_polling()
