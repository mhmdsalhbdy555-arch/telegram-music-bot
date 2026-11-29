import os
import telebot
import andro_cfw

andro_cfw.patch() 

TOKEN = os.environ.get('BOT_TOKEN')

if not TOKEN:
    print("ERROR: BOT_TOKEN is not set!")
    exit(1)

bot = telebot.TeleBot(TOKEN)

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "Salam! Man rabot music yab hastam. Zende shodam!")

print("Bot is running... in Telegram behesh payam bedid.")
bot.infinity_polling()
