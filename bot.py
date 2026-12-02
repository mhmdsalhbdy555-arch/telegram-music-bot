import os
import telebot
import sqlite3
from telebot import types

TOKEN = os.environ.get('BOT_TOKEN')
ADMIN_ID = 1851076954

bot = telebot.TeleBot(TOKEN)

# --- اتصال به دیتابیس ---
conn = sqlite3.connect('users.db', check_same_thread=False)
cursor = conn.cursor()
cursor.execute('''CREATE TABLE IF NOT EXISTS users 
                  (user_id INTEGER PRIMARY KEY, usage_count INTEGER DEFAULT 0, expiry_date TEXT DEFAULT NULL)''')
conn.commit()

# --- متن خوش‌آمدگویی ---
WELCOME_TEXT = """سلام!
من به شما کمک می‌کنم موسیقی را پیدا کنید.
یکی از این موارد را برای من ارسال کنید:

🎵 نام آهنگ یا هنرمند
🔤 متن آهنگ
🎙 پیام صوتی همراه با موسیقی
📷 ویدیو همراه با موسیقی
🎧 ضبط صدا
🎥 پیام ویدیویی همراه با موسیقی
🔗 لینک ویدیو به اینستاگرام، تیک تاک، یوتیوب و سایت‌های دیگر

استفاده شما تا ۳ بار رایگان.
• اشتراک ۴۵ روزه ( ۹۹ هزار تومان)
• اشتراک ۶ ماهه ( ۱۲۰ هزار تومان)

🌹 لذت ببرید"""

# --- دستور /start ---
@bot.message_handler(commands=['start'])
def send_welcome(message):
    markup = types.InlineKeyboardMarkup(row_width=1)
    btn_45 = types.InlineKeyboardButton("💳 خرید اشتراک ۴۵ روزه (۹۹ هزار تومان)", callback_data="buy_45")
    btn_180 = types.InlineKeyboardButton("💳 خرید اشتراک ۶ ماهه (۱۲۰ هزار تومان)", callback_data="buy_180")
    markup.add(btn_45, btn_180)
    
    bot.send_message(message.chat.id, WELCOME_TEXT, reply_markup=markup)

# --- مدیریت دکمه‌های خرید ---
@bot.callback_query_handler(func=lambda call: call.data.startswith('buy_'))
def handle_buy(call):
    plan = "۴۵ روزه" if call.data == "buy_45" else "۶ ماهه"
    bot.answer_callback_query(call.id, f"شما پلن {plan} را انتخاب کردید.")
    
    card_number = "6219861428594898"
    
    msg = bot.send_message(call.message.chat.id, 
        f"برای فعال‌سازی اشتراک {plan}، مبلغ را به شماره کارت زیر واریز کنید و **عکس رسید** را همینجا ارسال کنید:\n\n💳 `{card_number}`\n\nبه نام: محمد صالح عبدی", 
        parse_mode='Markdown')
    
    bot.register_next_step_handler(msg, receive_receipt, plan)

# --- دریافت رسید و ارسال به ادمین ---
def receive_receipt(message, plan):
    if message.content_type != 'photo':
        bot.send_message(message.chat.id, "❌ لطفا فقط عکس رسید پرداخت را ارسال کنید.")
        return

    cursor.execute("INSERT OR IGNORE INTO users (user_id) VALUES (?)", (message.from_user.id,))
    conn.commit()

    markup = types.InlineKeyboardMarkup(row_width=2)
    btn_approve = types.InlineKeyboardButton("✅ تایید", callback_data=f"approve_{message.from_user.id}_{plan}")
    btn_reject = types.InlineKeyboardButton("❌ رد", callback_data=f"reject_{message.from_user.id}")
    markup.add(btn_approve, btn_reject)

    bot.send_message(ADMIN_ID, 
        f"💰 **رسید جدید!**\n\nکاربر: {message.from_user.first_name}\nآیدی: `{message.from_user.id}`\nپلن درخواستی: {plan}", 
        parse_mode='Markdown', reply_markup=markup)
    
    bot.forward_message(ADMIN_ID, message.chat.id, message.message_id)
    bot.send_message(message.chat.id, "⏳ رسید شما برای مدیریت ارسال شد. لطفا منتظر تایید بمانید.")

# --- مدیریت تایید یا رد ادمین ---
@bot.callback_query_handler(func=lambda call: call.data.startswith('approve_') or call.data.startswith('reject_'))
def handle_admin_action(call):
    if call.from_user.id != ADMIN_ID:
        bot.answer_callback_query(call.id, "شما ادمین نیستید!", show_alert=True)
        return

    if call.data.startswith('approve_'):
        _, user_id, plan = call.data.split('_')
        expiry = "2024-12-31"
        cursor.execute("UPDATE users SET expiry_date=? WHERE user_id=?", (expiry, user_id))
        conn.commit()
        
        bot.edit_message_text(f"✅ تایید شد. کاربر {user_id} اشتراک {plan} گرفت.", call.message.chat.id, call.message.message_id)
        bot.send_message(user_id, f"🎉 تبریک! اشتراک {plan} شما فعال شد.")
    else:
        _, user_id = call.data.split('_')
        bot.edit_message_text(f"❌ رد شد.", call.message.chat.id, call.message.message_id)
        bot.send_message(user_id, "❌ متاسفانه رسید شما رد شد.")

print("Bot is running...")
bot.infinity_polling()
