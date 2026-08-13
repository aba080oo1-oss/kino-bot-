import telebot
import requests
from googletrans import Translator
from telebot.types import InlineKeyboardMarkup, InlineKeyboardButton

# Botingiz tokeni
TOKEN = "BOT_TOKENINGIZNI_SHU_YERGA_YOZING"
TMDB_API_KEY = "fa203f212125133d7b37cd54db231404"

bot = telebot.TeleBot(TOKEN)
translator = Translator()

@bot.message_handler(commands=['start'])
def send_welcome(message):
    # Namuna qismi bilan birga start matni
    welcome_text = (
        f"Assalomu alaykum, **{message.from_user.first_name}**! 🌟\n\n"
        "Men **Kino Olami** botiman. Men dunyo bo'ylab siz izlagan barcha kinoni tezda topib beraman.\n\n"
        "💡 **Qidiruv namunasi:**\n"
        "• *O'rgimchak odam*\n"
        "• *Avatar 2*\n"
        "• *Interstellar*\n\n"
        "Marhamat, kino nomini yozib yuboring!"
    )
    bot.reply_to(message, welcome_text, parse_mode="Markdown")

@bot.message_handler(func=lambda message: True)
def search_movie_global(message):
    user_text = message.text.strip()
    
    try:
        # Har qanday tildagi yozuvni inglizcha kino nomiga o'girish
        query = translator.translate(user_text, dest='en').text
    except:
        query = user_text

    # TMDB global bazasidan qidirish
    url = f"https://api.themoviedb.org/3/search/movie?api_key={TMDB_API_KEY}&query={query}&language=uz-UZ"
    response = requests.get(url).json()
    results = response.get('results', [])
    
    # Agar natija chiqmasa, ingliz tilida qayta urinish
    if not results:
        url_en = f"https://api.themoviedb.org/3/search/movie?api_key={TMDB_API_KEY}&query={query}&language=en-US"
        response = requests.get(url_en).json()
        results = response.get('results', [])

    if not results:
        bot.reply_to(message, "😔 Kechirasiz, bunday kino topilmadi.")
        return
    
    # Eng mos kelgan natija
    movie = results[0]
    title = movie.get('title', 'Nomaʼlum')
    overview = movie.get('overview', 'Maʼlumot mavjud emas.')
    poster_path = movie.get('poster_path')
    
    caption = (
        f"🎬 **Kino:** {title}\n\n"
        f"📖 **Mazmuni:** {overview}\n\n"
        f"⚠️ *Eslatma: Bu kinoning rasmiy treyleri (lavha).* "
    )

    markup = InlineKeyboardMarkup()
    markup.add(InlineKeyboardButton("▶️ To'liq treylerni ko'rish", url=f"https://www.youtube.com/results?search_query={title}+trailer"))
    
    if poster_path:
        poster_url = f"https://image.tmdb.org/t/p/w500{poster_path}"
        bot.send_photo(message.chat.id, poster_url, caption=caption, parse_mode="Markdown", reply_markup=markup)
    else:
        bot.send_message(message.chat.id, caption, parse_mode="Markdown", reply_markup=markup)
    
    # Har safar qidiruvdan keyin namuna bilan eslatma
    reminder_text = (
        "🔍 *Yana biror kino izlaysizmi?*\n"
        "Namuna: *Forsaj 9* yoki *Titanik*"
    )
    bot.send_message(message.chat.id, reminder_text, parse_mode="Markdown")

if __name__ == '__main__':
    bot.infinity_polling()
