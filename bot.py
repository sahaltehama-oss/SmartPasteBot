import telebot
import hashlib
from flask import Flask
from threading import Thread
import os

# سيتم سحب الرمز السري تلقائياً من إعدادات Railway
BOT_TOKEN = os.environ.get("BOT_TOKEN")

# التحقق من وجود الرمز لتجنب الأخطاء
if not BOT_TOKEN:
    print("خطأ: لم يتم العثور على المتغير BOT_TOKEN. تأكد من إضافته في إعدادات Railway.")
    exit(1)

# الملح السري (مطابق للتطبيق)
SECRET_SALT = "SAHALTEHAMA_2024_SECURE"

# ==========================================
# 🔒 كلمة المرور السرية للبوت (يمكنك تغييرها لأي كلمة تريدها)
BOT_PASSWORD = "sahaltehama@2024" 
# ==========================================

bot = telebot.TeleBot(BOT_TOKEN)

# قائمة لحفظ المستخدمين الذين أدخلوا كلمة المرور بنجاح
authorized_users = set()

# --- خادم ويب وهمي لإبقاء Railway مستيقظاً ---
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
# -------------------------------------------

# رسالة الترحيب
@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = message.from_user.id
    if user_id in authorized_users:
        bot.reply_to(message, "أهلاً بك مجدداً! 🤖\n\nيرجى إرسال (كود الجهاز) المكون من 8 أحرف.")
    else:
        bot.reply_to(message, "🔒 البوت محمي. يرجى إرسال (كلمة المرور) للوصول إلى مولد المفاتيح:")

# استقبال الرسائل (كلمة المرور أو كود الجهاز)
@bot.message_handler(func=lambda message: True)
def handle_message(message):
    user_id = message.from_user.id
    text = message.text.strip()

    # 1. إذا لم يكن المستخدم مصرحاً له، تحقق من كلمة المرور
    if user_id not in authorized_users:
        if text == BOT_PASSWORD:
            authorized_users.add(user_id)
            bot.reply_to(message, "✅ كلمة المرور صحيحة!\n\nأرسل الآن (كود الجهاز) المكون من 8 أحرف للحصول على مفتاح التفعيل.")
        else:
            bot.reply_to(message, "❌ كلمة المرور غير صحيحة. لا يمكنك استخدام البوت.")
        return

    # 2. إذا كان المستخدم مصرحاً له، تعامل مع كود الجهاز
    device_code = text.upper()
    
    if len(device_code) != 8:
        bot.reply_to(message, "❌ خطأ: كود الجهاز يجب أن يكون 8 أحرف بالضبط. يرجى مراجعة شاشة التفعيل وإرسال الكود مرة أخرى.")
        return
    
    # حساب المعادلة (MD5)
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
