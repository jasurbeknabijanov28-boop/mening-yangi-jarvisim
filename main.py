import os
import logging
from telegram import Update
from telegram.ext import Application, CommandHandler, MessageHandler, filters, ContextTypes
import google.generativeai as genai
from duckduckgo_search import DDGS

# Loglarni sozlash
logging.basicConfig(format='%(asctime)s - %(name)s - %(levelname)s - %(message)s', level=logging.INFO)

# 🔑 SIZNING TO'G'RI TOKENLARINGIZ:
BOT_TOKEN = "8723234774:AAEK-oLvIVFLlPV7n7ZF4UEaNh6wStR9RHU"
GEMINI_API_KEY = "AQ.Ab8RN6KkdaFdPKOk9o_klMggikxuVLwKJ2ck6udC3SG_JYxxzg"

# Gemini AI (Eng oxirgi 1.5-flash modeli)
genai.configure(api_key=GEMINI_API_KEY)
model = genai.GenerativeModel('gemini-1.5-flash')

# Internetdan qidirish funksiyasi
def internetdan_qidirish(sorov: str) -> str:
    try:
        with DDGS() as ddgs:
            results = [r['body'] for r in ddgs.text(sorov, max_results=3)]
            if results:
                return "\n".join(results)
    except Exception as e:
        logging.error(f"Qidiruvda xatolik: {e}")
    return ""

# /start buyrug'i
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("Salom! Men sizning mutlaqo yangi aqlli AI yordamchingizman. Menga istalgan savolingizni bering!")

# Xabarlarga javob berish funksiyasi
async def javob_berish(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_text = update.message.text
    await update.message.reply_chat_action(action="typing")
    
    kontekst = "Sen aqlli va foydali AI yordamchisan. Foydalanuvchiga aniq va tushunarli javob ber."
    
    if "qidir" in user_text.lower() or "internetdan" in user_text.lower():
        qidiruv_matni = user_text.replace("qidir", "").replace("internetdan", "").strip()
        malumot = internetdan_qidirish(qidiruv_matni)
        if malumot:
            kontekst += f"\nInternetdan topilgan ma'lumotlar: {malumot}"

    try:
        response = model.generate_content(f"{kontekst}\nFoydalanuvchi: {user_text}")
        await update.message.reply_text(response.text)
    except Exception as e:
        logging.error(f"Gemini xatosi: {e}")
        await update.message.reply_text("Kechirasiz, hozir javob tayyorlashda xatolik bo'ldi. Birozdan so'ng qayta urinib ko'ring.")

# Botni ishga tushirish
def main():
    from threading import Thread
    from http.server import SimpleHTTPRequestHandler, HTTPServer
    
    def run_dummy_server():
        port = int(os.environ.get("PORT", 10000))
        server = HTTPServer(('0.0.0.0', port), SimpleHTTPRequestHandler)
        server.serve_forever()
        
    Thread(target=run_dummy_server, daemon=True).start()

    app = Application.builder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, javob_berish))
    
    print("Yangi bot ishga tushdi...")
    app.run_polling()

if __name__ == '__main__':
    main()
