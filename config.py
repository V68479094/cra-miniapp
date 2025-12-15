import os
from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
ADMIN_ID = int(os.getenv("ADMIN_ID", "0"))
ADMIN_IDS = [ADMIN_ID, 7854568199, 8459274915]  # Список всех администраторов

# Каналы для уведомлений
WITHDRAW_CHANNEL_ID = -1003380718466  # Канал для заявок на вывод
DEPOSIT_CHANNEL_ID = -1003232072496  # Канал для уведомлений о пополнениях
SUPPORT_CHANNEL_ID = -1003454969608  # Канал для обращений в поддержку
GAMES_CHAT_ID = -1003369531749  # Чат с играми для уведомлений о пополнении

# CryptoBot API
CRYPTOBOT_API_TOKEN = os.getenv("CRYPTOBOT_API_TOKEN", "")

# Ссылки
CHAT_GAMES_LINK = os.getenv("CHAT_GAMES_LINK", "https://t.me/rstcasins")
REFERRAL_LINK = os.getenv("REFERRAL_LINK", "https://t.me/+your_ref_link")
RULES_LINK = os.getenv("RULES_LINK", "https://telegra.ph/PRAVILA-RST-CASINO-10-28")
RST_LINK = os.getenv("RST_LINK", "https://t.me/rstcasins")
CRASH_WEBAPP_URL = os.getenv("CRASH_WEBAPP_URL", "https://your-domain.com/crash")  # URL для мини-приложения Краш

# Database
DB_HOST = os.getenv("DB_HOST", "localhost")
DB_NAME = os.getenv("DB_NAME", "telegram_bot")
DB_USER = os.getenv("DB_USER", "postgres")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")

# Настройки игр
MIN_BET = 0.5
MAX_BET = 100  # Максимальная сумма ставки
MIN_UPGRADE = 10  # Минимальная сумма для апгрейда
MAX_UPGRADE = 50  # Максимальная сумма для апгрейда
MIN_WITHDRAW = 50
MAX_WITHDRAW = 100  # Максимальная сумма вывода
MIN_DEPOSIT = 1  # Минимальная сумма пополнения
REFERRAL_PERCENT = 30  # 30% от пополнения реферала
FIRST_DEPOSIT_BONUS = 20  # 20% бонус к первому пополнению
ADMIN_FEE = 2  # 2% комиссия администратору
GAME_WIN_FEE = 5  # 5% комиссия с выигрыша в играх
STAR_TO_RUB = float(os.getenv("STAR_TO_RUB", "1.37"))  # Сколько единиц оплаты за 1 ⭐
MIN_STARS = 10  # Минимальная сумма пополнения через Stars (в звездах)
USD_TO_STARS = 50  # Курс: 1 USD = 50 ⭐
STARS_RECEIVER_USERNAME = "@prisutstviye"  # Получатель подарков Telegram Stars

# Стикер для приветственного сообщения (file_id стикера из Telegram)
# Чтобы получить file_id: отправьте стикер боту @userinfobot или используйте @getidsbot
WELCOME_STICKER = os.getenv("WELCOME_STICKER", "")  # Оставьте пустым, если не нужен стикер

# Пути к фото (относительные пути для работы на любом сервере)
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PHOTOS_DIR = os.path.join(BASE_DIR, 'photos')
PHOTOS = {
    'welcome': os.path.join(PHOTOS_DIR, 'bbb.jpg'),
    'profile': os.path.join(PHOTOS_DIR, 'profile.jpg'),
    'games': os.path.join(PHOTOS_DIR, 'bbb.jpg'),
    'cases': os.path.join(PHOTOS_DIR, 'cases.jpg'),
    'info': os.path.join(PHOTOS_DIR, 'bbb.jpg'),
    'baccarat': os.path.join(PHOTOS_DIR, 'bbb.jpg'),
    'blackjack': os.path.join(PHOTOS_DIR, 'bbb.jpg'),
    'cufa': os.path.join(PHOTOS_DIR, 'bbb.jpg'),
    'roulette': os.path.join(PHOTOS_DIR, 'bbb.jpg'),
    'jackpot': os.path.join(PHOTOS_DIR, 'bbb.jpg'),
    'other_games': os.path.join(PHOTOS_DIR, 'bbb.jpg'),
    'deposit': os.path.join(PHOTOS_DIR, 'poplnenie.jpg'),
    'withdraw': os.path.join(PHOTOS_DIR, 'vivod.jpg'),
    'stats': os.path.join(PHOTOS_DIR, 'bbb.jpg'),
    'cryptobot': os.path.join(PHOTOS_DIR, 'bbb.jpg'),
    'referral': os.path.join(PHOTOS_DIR, 'referals.jpg'),
    'upgrade': os.path.join(PHOTOS_DIR, 'upgrade.jpg'),
}

