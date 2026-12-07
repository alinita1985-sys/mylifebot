import telebot
import os
import json
import random
from datetime import date, datetime

# --- ДОБАВЛЕНО ДЛЯ RENDER ---
import threading
from http.server import HTTPServer, BaseHTTPRequestHandler

TOKEN = os.environ.get('TELEGRAM_TOKEN')
if not TOKEN:
    raise ValueError("Не найден TELEGRAM_TOKEN!")

bot = telebot.TeleBot(TOKEN)
DATA_FILE = 'data.json'

def load_data():
    if os.path.exists(DATA_FILE):
        try:
            with open(DATA_FILE, 'r', encoding='utf-8') as f:
                return json.load(f)
        except:
            return {}
    return {}

def save_data(data):
    with open(DATA_FILE, 'w', encoding='utf-8') as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

ACTIONS = {
    # Здоровье - тело
    'тренировка': ('health', 'body', 3),
    'пробежка': ('health', 'body', 3),
    'зарядка': ('health', 'body', 1),
    # Здоровье - питание
    'вода': ('health', 'food', 1),
    'еда': ('health', 'food', 1),
    'не есть после 18': ('health', 'food', 1),
    # Здоровье - режим
    'сон': ('health', 'regime', 1),
    'витамины': ('health', 'regime', 1),
    'обследование': ('health', 'regime', 2),
    'уход за собой': ('health', 'regime', 1),
    # Финансы - учёт
    'учет': ('finance', 'account', 1),
    'итоги недели': ('finance', 'account', 1),
    'wb отчет': ('finance', 'account', 1),
    # Финансы - сейчас
    'выставить вещь': ('finance', 'now', 2),
    'продать вещь': ('finance', 'now', 2),
    'онлайн продукт': ('finance', 'now', 2),
    'источник денег': ('finance', 'now', 2),
    'продвинуть wb': ('finance', 'now', 2),
    # Финансы - капитал
    'отложить': ('finance', 'capital', 2),
    'вклад': ('finance', 'capital', 2),
    'инвестиции': ('finance', 'capital', 2),
    'лотерея': ('finance', 'capital', 2),
    # Карьера - репетиторство
    'урок': ('career', 'tutor', 1),
    'подготовка': ('career', 'tutor', 2),
    'домашка': ('career', 'tutor', 2),
    # Карьера - блог
    'снять видео': ('career', 'blog', 2),
    'выставить видео': ('career', 'blog', 3),
    'лиды': ('career', 'blog', 2),
    'обучение блогингу': ('career', 'blog', 2),
    # Карьера - продукты
    'изучить материал': ('career', 'product', 2),
    'создать материал': ('career', 'product', 2),
    'собрать продукт': ('career', 'product', 2),
    # Добор - остаток
    'хобби': ('extra', 'extra', 2),
    'поездка': ('extra', 'extra', 2),
    'досуг': ('extra', 'extra', 2),
    'отдых': ('extra', 'extra', 1),
    'время с ребенком': ('extra', 'extra', 1),
    'быт': ('extra', 'extra', 1),
    'отношения': ('extra', 'extra', 1),
    'разговор с близкими': ('extra', 'extra', 1),
    # Отказы
    'сладкое': ('refuse', 'refuse', 1),
    'соцсети': ('refuse', 'refuse', 1),
    'лишние траты': ('refuse', 'refuse', 1),
    'сериалы': ('refuse', 'refuse', 1),
}

CARDS = [
    "🌟 Звезда — день удачи. Загадай желание, Вселенная слушает.",
    "🍀 Клевер — маленькая неожиданная прибыль или приятность.",
    "🔥 Сила — справишься с тем, что казалось тяжёлым.",
    "🌙 Луна — доверься интуиции, ответ уже внутри.",
    "🎁 Дар — сегодня тебе что-то дадут: помощь, идею, комплимент.",
    "🚪 Дверь — откроется возможность. Не проходи мимо.",
    "🧭 Компас — ты на верном пути, даже если не видно.",
    "💎 Кристалл — ясность. Решение придёт сегодня.",
    "🕊️ Птица — хорошие новости или весточка.",
    "🎯 Мишень — сегодня твой день. Делай главное.",
    "🌞 Солнце — энергия и радость. Позволь себе сиять.",
    "🌊 Волна — отпусти контроль, всё идёт как надо.",
    "🌱 Росток — то, что ты посадила, начинает расти.",
    "⭐ Полярная звезда — ты знаешь куда идти. Иди.",
    "🎨 Творчество — сегодня придут необычные идеи. Лови.",
    "🔑 Ключ — решение уже рядом, чуть внимательнее.",
    "🌈 Радуга — после трудного приходит светлое.",
    "🦋 Бабочка — перемена к лучшему. Не бойся.",
    "🍯 Мёд — жизнь подсластит день. Прими с благодарностью.",
    "🌿 Трава — заземлись, отдохни, восстановись.",
    "🏔️ Гора — ты выше, чем думаешь. Смотри с высоты.",
    "🕯️ Свеча — маленький свет разгоняет тьму. Ты этот свет.",
    "🪞 Зеркало — увидишь себя настоящую. Это красиво.",
    "🌊 Океан — в тебе огромная сила. Доверься.",
    "🎵 Мелодия — день будет звучать красиво. Услышь.",
    "🐈 Кошка — мягкость и грация. Позволь себе отдых.",
    "🌻 Подсолнух — поворачивайся к свету. Он есть.",
    "🪶 Перо — легкость. Отпусти лишнее.",
    "🧿 Оберег — ты под защитой. Всё будет хорошо.",
    "🌙✨ Звёздная ночь — мечтай смело. Мечты сбываются.",
]

def get_today():
    return str(date.today())

def reset_if_new_day(u):
    today = get_today()
    if u.get('last_date') != today:
        u['health'] = 0
        u['finance'] = 0
        u['career'] = 0
        u['extra_used'] = 0
        u['refuse_used'] = 0
        u['extra_to'] = ''
        u['refuse_to'] = ''
        u['actions'] = []
        u['last_date'] = today
        u['cards_done'] = False
    return u

def progress_bar(val, mx=5):
    filled = min(val, mx)
    return "█" * filled + "░" * (mx - filled)

@bot.message_handler(commands=['start'])
def start(message):
    data = load_data()
    uid = str(message.chat.id)
    data[uid] = reset_if_new_day(data.get(uid, {}))
    data[uid]['last_date'] = get_today()
    data[uid]['streak'] = data[uid].get('streak', 0)
    data[uid]['xp'] = data[uid].get('xp', 0)
    data[uid]['level'] = data[uid].get('level', 1)
    data[uid]['cards_on'] = True
    data[uid]['streak_checked'] = data[uid].get('streak_checked', '')
    save_data(data)
    bot.reply_to(message,
        "🎮 *Игра в жизнь запущена!*\n\n"
        "Норма дня: 5 (здоровье) + 5 (финансы) + 5 (карьера) = 15\n"
        "Добор: остаток до 2 + отказы до 1\n\n"
        "Пиши действия: `тренировка`, `видео`, `отложить`...\n\n"
        "*Команды:*\n"
        "/status — прогресс и круг\n"
        "/actions — список действий\n"
        "/cards — вкл/выкл карты\n"
        "/help — помощь",
        parse_mode='Markdown')

@bot.message_handler(commands=['help'])
def help_cmd(message):
    bot.reply_to(message,
        "📖 *Как играть:*\n\n"
        "1. Пиши действие (например `тренировка`)\n"
        "2. Бот начислит баллы\n"
        "3. Закрой 3 сферы до 5 = круг закрыт\n"
        "4. Добор: до 2 из остатка + до 1 из отказов\n"
        "5. Стрик 7+ → карта дня от Вселенной\n\n"
        "Смотри /actions")

@bot.message_handler(commands=['cards'])
def cards_toggle(message):
    data = load_data()
    uid = str(message.chat.id)
    if uid not in data:
        bot.reply_to(message, "Сначала /start")
        return
    data[uid]['cards_on'] = not data[uid].get('cards_on', True)
    save_data(data)
    state = "включены" if data[uid]['cards_on'] else "выключены"
    bot.reply_to(message, f"🌌 Карты {state}.")

@bot.message_handler(commands=['actions'])
def list_actions(message):
    text = "📋 *Действия:*\n\n"
    for act, (sphere, sub, pts) in ACTIONS.items():
        if sphere == 'extra' or sphere == 'refuse':
            continue
        text += f"`{act}` — {pts}\n"
    text += "\n🎁 *Добор (до 2):*\n"
    for act, (sphere, sub, pts) in ACTIONS.items():
        if sphere == 'extra':
            text += f"`{act}` — {pts}\n"
    text += "\n🚫 *Отказы (до 1):*\n"
    for act, (sphere, sub, pts) in ACTIONS.items():
        if sphere == 'refuse':
            text += f"`{act}` — {pts}\n"
    bot.reply_to(message, text, parse_mode='Markdown')

@bot.message_handler(commands=['status'])
def status(message):
    data = load_data()
    uid = str(message.chat.id)
    if uid not in data:
        bot.reply_to(message, "Сначала /start")
        return
    u = reset_if_new_day(data[uid])
    data[uid] = u
    save_data(data)
    h, f, c = u.get('health', 0), u.get('finance', 0), u.get('career', 0)
    total = h + f + c
    extra = u.get('extra_used', 0)
    refuse = u.get('refuse_used', 0)
    streak = u.get('streak', 0)
    xp = u.get('xp', 0)
    level = u.get('level', 1)

    text = f"📊 *День* ({get_today()})\n\n"
    text += f"❤️ Здоровье: {h}/5 {progress_bar(h)}\n"
    text += f"💰 Финансы:  {f}/5 {progress_bar(f)}\n"
    text += f"📚 Карьера:  {c}/5 {progress_bar(c)}\n"
    text += "────────────────\n"
    text += f"*Итого: {total}/15*\n\n"
    if extra > 0:
        text += f"🎁 Добор остаток: {extra}/2\n"
    if refuse > 0:
        text += f"🚫 Добор отказы: {refuse}/1\n"
    text += f"\n🔥 Стрик: {streak}\n"
    text += f"⭐ XP: {xp} | Уровень: {level}"
    if total >= 15:
        text += "\n\n✅ *Круг закрыт!*"
    else:
        text += f"\n\n⚡ До нормы: {15 - total}"
    bot.reply_to(message, text, parse_mode='Markdown')

@bot.message_handler(func=lambda m: True)
def handle_action(message):
    text = message.text.lower().strip()
    data = load_data()
    uid = str(message.chat.id)
    if uid not in data:
        bot.reply_to(message, "Сначала /start")
        return
    u = reset_if_new_day(data[uid])
    if text not in ACTIONS:
        bot.reply_to(message, f"❓ Не знаю '{text}'. Смотри /actions")
        return
    sphere, sub, pts = ACTIONS[text]

    if sphere == 'extra':
        if u.get('extra_used', 0) + pts > 2:
            bot.reply_to(message, f"❌ Лимит добора (остаток): 2. Уже {u.get('extra_used', 0)}")
            return
        u['extra_used'] = u.get('extra_used', 0) + pts
        target = u.get('extra_to')
        if not target:
            bot.reply_to(message, "🎁 Куда зачесть добор? Напиши: /extra_health /extra_finance /extra_career")
            return
        u[target] = u.get(target, 0) + pts
        msg = f"🎁 +{pts} (добор в {target})"

    elif sphere == 'refuse':
        if u.get('refuse_used', 0) + pts > 1:
            bot.reply_to(message, f"❌ Лимит добора (отказы): 1. Уже {u.get('refuse_used', 0)}")
            return
        u['refuse_used'] = u.get('refuse_used', 0) + pts
        target = u.get('refuse_to')
        if not target:
            bot.reply_to(message, "🚫 Куда зачесть отказ? Напиши: /refuse_health /refuse_finance /refuse_career")
            return
        u[target] = u.get(target, 0) + pts
        msg = f"🚫 +{pts} (добор в {target})"

    else:
        u[sphere] = u.get(sphere, 0) + pts
        msg = f"✅ +{pts} ({sphere})"

    u['actions'] = u.get('actions', []) + [text]
    u['xp'] = u.get('xp', 0) + pts * 10
    new_level = 1 + u['xp'] // 100
    if new_level > u.get('level', 1):
        u['level'] = new_level
        msg += f"\n🎉 *Новый уровень: {new_level}!*"

    h, f, c = u.get('health', 0), u.get('finance', 0), u.get('career', 0)
    if h >= 5 and f >= 5 and c >= 5 and u.get('streak_checked') != get_today():
        u['streak'] = u.get('streak', 0) + 1
        u['streak_checked'] = get_today()
        msg += f"\n\n🔥 *Круг закрыт! Стрик: {u['streak']}*"

        if u['streak'] >= 7 and u.get('cards_on', True) and not u.get('cards_done'):
            u['cards_done'] = True
            cards = random.sample(CARDS, 3)
            u['card_options'] = cards
            msg += "\n\n🌌 *Вселенная готова открыть карту. Выбери одну:*\n"
            for i, card in enumerate(cards, 1):
                msg += f"\n{i}. 🂠 Рубашка {i}"

    data[uid] = u
    save_data(data)
    bot.reply_to(message, f"{msg}\n\n❤️{h}/5 💰{f}/5 📚{c}/5", parse_mode='Markdown')

@bot.message_handler(commands=['extra_health', 'extra_finance', 'extra_career'])
def set_extra_target(message):
    data = load_data()
    uid = str(message.chat.id)
    if uid not in data:
        bot.reply_to(message, "Сначала /start")
        return
    cmd = message.text[1:]
    target = cmd.replace('extra_', '')
    data[uid]['extra_to'] = target
    save_data(data)
    bot.reply_to(message, f"🎁 Добор из остатка пойдёт в {target}. Пиши действие.")

@bot.message_handler(commands=['refuse_health', 'refuse_finance', 'refuse_career'])
def set_refuse_target(message):
    data = load_data()
    uid = str(message.chat.id)
    if uid not in data:
        bot.reply_to(message, "Сначала /start")
        return
    cmd = message.text[1:]
    target = cmd.replace('refuse_', '')
    data[uid]['refuse_to'] = target
    save_data(data)
    bot.reply_to(message, f"🚫 Добор из отказов пойдёт в {target}. Пиши действие.")

@bot.message_handler(func=lambda m: m.text and m.text.strip() in ['1', '2', '3'])
def pick_card(message):
    data = load_data()
    uid = str(message.chat.id)
    if uid not in data:
        return
    u = data[uid]
    options = u.get('card_options', [])
    if not options:
        bot.reply_to(message, "Сейчас карт нет.")
        return
    idx = int(message.text.strip()) - 1
    if idx < 0 or idx >= len(options):
        bot.reply_to(message, "Выбери 1, 2 или 3.")
        return
    card = options[idx]
    u['card_options'] = []
    u['xp'] = u.get('xp', 0) + 5
    save_data(data)
    bot.reply_to(message, f"🌌 *Твоя карта дня:*\n\n{card}\n\n+5 XP", parse_mode='Markdown')

# --- ВЕБ-СЕРВЕР ДЛЯ RENDER ---
class HealthHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header('Content-type', 'text/plain')
        self.end_headers()
        self.wfile.write(b"OK")
    def log_message(self, format, *args):
        pass

def run_health_server():
    port = int(os.environ.get('PORT', 10000))
    server = HTTPServer(('0.0.0.0', port), HealthHandler)
    server.serve_forever()

if __name__ == '__main__':
    # Запускаем мини-сервер в фоне
    threading.Thread(target=run_health_server, daemon=True).start()
    # Запускаем самого бота
    bot.infinity_polling()