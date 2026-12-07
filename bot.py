import telebot
import hashlib
from flask import Flask
from threading import Thread
import os

# الرمز السري الخاص بالبوت
BOT_TOKEN = "8903046796:AAG_iPvo82Fb-t7C50-SI2TbabNh46-jtGo"

# الملح السري (مطابق للتطبيق)
SECRET_SALT = "SAHALTEHAMA_2024_SECURE"

bot = telebot.TeleBot(BOT_TOKEN)

app = Flask('')
@app.route('/')
def home():
    return "Bot is alive!"

def run():
    port = int(os.environ.get('PORT', 8080))
    app.run(host='0.0.0.0', port=port)

def keep_alive():
    t = Thread(target=run)
    t.start()

@bot.message_handler(commands=['start'])
def send_welcome(message):
    bot.reply_to(message, "أهلاً بك في بوت تفعيل Smart Paste! 🤖\n\nيرجى إرسال (كود الجهاز) المكون من 8 أحرف لكي أعطيك مفتاح التفعيل فوراً.")

@bot.message_handler(func=lambda message: True)
def handle_device_code(message):
    device_code = message.text.strip().upper()
    
    if len(device_code) != 8:
        bot.reply_to(message, "❌ خطأ: كود الجهاز يجب أن يكون 8 أحرف بالضبط. يرجى مراجعة شاشة التفعيل في التطبيق وإرسال الكود مرة أخرى.")
        return
    
    input_str = device_code + SECRET_SALT
    md5_hash = hashlib.md5(input_str.encode()).hexdigest()
    activation_key = md5_hash[:10].upper()
    
    response = (
        f"✅ تم التحقق بنجاح!\n\n"
        f"كود جهازك: `{device_code}`\n"
        f"مفتاح التفعيل الخاص بك هو:\n"
        f"`{activation_key}`\n\n"
        f"قم بنسخ المفتاح ووضعه في التطبيق واضغط 'تفعيل الآن'."
    )
    bot.reply_to(message, response, parse_mode='Markdown')

keep_alive()
print("البوت يعمل الآن...")
bot.infinity_polling()
