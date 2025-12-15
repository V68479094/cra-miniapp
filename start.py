from aiogram import Router, F
from aiogram.types import (
    Message,
    CallbackQuery,
    FSInputFile,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from database.db import db
from database.models import User
from keyboards.inline import (
    main_menu_keyboard,
    info_keyboard,
    games_menu_keyboard,
    profile_keyboard,
    back_main_keyboard,
    coming_soon_keyboard,
    reply_main_keyboard,
)
from config import PHOTOS, ADMIN_IDS
from utils.currency import format_stars
import logging

router = Router()
logger = logging.getLogger(__name__)

def _text_matches(variants):
    lowered = {variant.casefold() for variant in variants}
    return lambda message: message.text and message.text.casefold() in lowered

def format_amount(value: float) -> str:
    return format_stars(value)

@router.message(Command("start"), F.chat.type == "private")
async def cmd_start(message: Message):
    user_id = message.from_user.id
    username = message.from_user.username or ""
    
    # Проверка наличия username
    if not username:
        await message.answer(
            "❌ Для использования бота необходимо установить username в настройках Telegram.\n\n"
            "Как установить username:\n"
            "1. Откройте настройки Telegram\n"
            "2. Перейдите в раздел 'Имя пользователя'\n"
            "3. Установите username\n\n"
            "После установки username напишите /start снова."
        )
        return
    
    # Получаем или создаем пользователя
    user = db.get_user(user_id)
    if not user:
        # Проверяем реферальную ссылку
        referrer_id = None
        if len(message.text.split()) > 1:
            ref_code = message.text.split()[1]
            if ref_code.startswith('ref-'):
                try:
                    referrer_id = int(ref_code.split('-')[1])
                except:
                    pass
        
        user = User(user_id=user_id, username=username)
        if referrer_id:
            user.referrer_id = referrer_id
        
        db.create_user(user)
        logger.info(f"Создан новый пользователь: {user_id}")
    
    # Отправляем приветственное сообщение
    welcome_photo = None
    if PHOTOS.get('welcome'):
        welcome_photo = FSInputFile(PHOTOS['welcome'])
    
    welcome_text = "⚡️Добро пожаловать в Wonk mini-game"
    
    # Отправляем стикер (если указан в config)
    try:
        from config import WELCOME_STICKER
        if WELCOME_STICKER:
            await message.answer_sticker(WELCOME_STICKER)
    except:
        pass
    
    # Проверяем, является ли пользователь админом
    is_admin = user_id in ADMIN_IDS
    
    await message.answer(
        "⌨️ Быстрый доступ доступен через кнопки ниже.",
        reply_markup=reply_main_keyboard(is_admin=is_admin)
    )
    
    if welcome_photo:
        await message.answer_photo(
            photo=welcome_photo,
            caption=welcome_text,
            reply_markup=main_menu_keyboard(),
            parse_mode='HTML'
        )
    else:
        await message.answer(
            welcome_text,
            reply_markup=main_menu_keyboard(),
            parse_mode='HTML'
        )

@router.callback_query(F.data == "back_main")
async def back_to_main(callback: CallbackQuery):
    main_photo = FSInputFile(PHOTOS['welcome']) if PHOTOS.get('welcome') else None
    
    text = "⚡️Добро пожаловать в Wonk mini-game"
    
    # Отправляем стикер (если указан в config)
    try:
        from config import WELCOME_STICKER
        if WELCOME_STICKER:
            await callback.message.answer_sticker(WELCOME_STICKER)
    except:
        pass
    
    # Проверяем, является ли пользователь админом
    is_admin = callback.from_user.id in ADMIN_IDS
    
    await callback.message.answer(
        "⌨️ Быстрый доступ доступен через кнопки ниже.",
        reply_markup=reply_main_keyboard(is_admin=is_admin)
    )
    
    if main_photo:
        await callback.message.answer_photo(
            photo=main_photo,
            caption=text,
            reply_markup=main_menu_keyboard(),
            parse_mode='HTML'
        )
        try:
            await callback.message.delete()
        except Exception:
            pass
    else:
        await callback.message.edit_text(
            text,
            reply_markup=main_menu_keyboard(),
            parse_mode='HTML'
        )
    await callback.answer()

@router.callback_query(F.data == "games")
async def show_games(callback: CallbackQuery):
    games_photo = FSInputFile(PHOTOS['games']) if PHOTOS.get('games') else None
    
    if games_photo:
        await callback.message.answer_photo(
            photo=games_photo,
            caption="🎮 Выберите игру:",
            reply_markup=games_menu_keyboard()
        )
        try:
            await callback.message.delete()
        except Exception:
            pass
    else:
        await callback.message.answer(
            "🎮 Выберите игру:",
            reply_markup=games_menu_keyboard()
        )
        try:
            await callback.message.delete()
        except Exception:
            pass
    await callback.answer()

@router.callback_query(F.data == "cases")
async def show_cases(callback: CallbackQuery):
    await callback.message.answer("🚫 На данный момент пусто!", reply_markup=back_main_keyboard())
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.answer()

@router.callback_query(F.data == "info")
async def show_info(callback: CallbackQuery):
    info_photo = FSInputFile(PHOTOS['info']) if PHOTOS.get('info') else None
    
    text = (
        "💎 Wonk mini-game — надежный проект с честными выплатами и мгновенными пополнениями.\n\n"
        "Мы создали пространство, где каждый участник чувствует уверенность и безопасность. "
        "Все выплаты проходят стабильно — ты всегда получаешь свои средства.\n\n"
        "⚡️ Пополнение — быстро и удобно: без ожиданий и лишних действий.\n\n"
        "🔐 100% прозрачность — никаких скрытых условий и пустых обещаний. "
        "Мы работаем на репутацию, доверие и долгосрочное сотрудничество.\n\n"
        "😛 Твоя уверенность — наш главный приоритет. Присоединяйся и убедись лично."
    )
    
    if info_photo:
        await callback.message.answer_photo(
            photo=info_photo,
            caption=text,
            reply_markup=info_keyboard()
        )
        try:
            await callback.message.delete()
        except Exception:
            pass
    else:
        await callback.message.edit_text(
            text,
            reply_markup=info_keyboard()
        )
    await callback.answer()

async def send_profile_view(target_message: Message, user: User):
    profile_photo_path = PHOTOS.get('profile')
    
    text = f"""🌐 Данные TG аккаунта:
 ID: {user.user_id}
 Username: @{user.username or 'не указан'}

💰 Данные аккаунта в боте:
Основной баланс: {format_amount(user.balance)}
Бонусный баланс: {format_amount(user.bonus_balance)}
 Дата регистрации: {user.registration_date.strftime('%d.%m.%Y')}"""
    
    if profile_photo_path:
        await target_message.answer_photo(
            photo=FSInputFile(profile_photo_path),
            caption=text,
            reply_markup=profile_keyboard()
        )
    else:
        await target_message.answer(
            text,
            reply_markup=profile_keyboard()
        )

@router.callback_query(F.data == "profile")
async def show_profile(callback: CallbackQuery):
    user = db.get_user(callback.from_user.id)
    if not user:
        await callback.answer("Пользователь не найден", show_alert=True)
        return
    
    await send_profile_view(callback.message, user)
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.answer()
    
@router.message(_text_matches({"🖥 профиль", "профиль"}))
async def profile_button_handler(message: Message):
    user = db.get_user(message.from_user.id)
    if not user:
        await message.answer("Пользователь не найден")
        return
    
    await send_profile_view(message, user)

async def process_support_request(target_message: Message, bot, user: User, delete_previous: bool = False):
    """Просим пользователя написать текст для поддержки"""
    text = "💬 Напишите ваш вопрос или сообщение в поддержку:"
    await target_message.answer(text)
    
    if delete_previous:
        try:
            await target_message.delete()
        except:
            pass

@router.callback_query(F.data == "support")
async def support(callback: CallbackQuery, state: FSMContext):
    from aiogram.fsm.context import FSMContext
    from handlers.support import SupportStates
    user = db.get_user(callback.from_user.id)
    if not user:
        # Создаем пользователя, если его нет (для старых участников)
        username = callback.from_user.username or ""
        user = User(user_id=callback.from_user.id, username=username)
        db.create_user(user)
        logger.info(f"Создан новый пользователь для поддержки: {user.user_id}")
    
    await process_support_request(callback.message, callback.bot, user, delete_previous=True)
    await state.set_state(SupportStates.user_in_support)
    await callback.answer()

@router.message(_text_matches({"🛠 техподдержка", "техподдержка", "техническая поддержка", "поддержка"}))
async def support_button_handler(message: Message, state: FSMContext):
    from handlers.support import SupportStates
    user = db.get_user(message.from_user.id)
    if not user:
        # Создаем пользователя, если его нет (для старых участников)
        username = message.from_user.username or ""
        user = User(user_id=message.from_user.id, username=username)
        db.create_user(user)
        logger.info(f"Создан новый пользователь для поддержки: {user.user_id}")
    
    await process_support_request(message, message.bot, user, delete_previous=False)
    await state.set_state(SupportStates.user_in_support)

# Обработчики для gift и promocodes перенесены в отдельные модули
# handlers/gift.py и handlers/promocodes.py

