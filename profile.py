from aiogram import Router, F
from aiogram.types import CallbackQuery, Message, FSInputFile
from database.db import db
from keyboards.inline import (
    withdraw_menu_keyboard,
    stats_keyboard,
    back_main_keyboard
)
from config import MIN_WITHDRAW, ADMIN_ID, PHOTOS
from utils.currency import format_stars

def format_amount(value: float) -> str:
    return format_stars(value)
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

router = Router()

def _text_matches(variants):
    lowered = {variant.casefold() for variant in variants}
    return lambda message: message.text and message.text.casefold() in lowered

class WithdrawStates(StatesGroup):
    waiting_for_confirmation = State()

@router.callback_query(F.data == "withdraw")
async def show_withdraw_menu(callback: CallbackQuery):
    user = db.get_user(callback.from_user.id)
    if not user:
        await callback.answer("Пользователь не найден", show_alert=True)
        return
    
    await send_withdraw_menu(callback.message, user, delete_previous=True)
    await callback.answer()

async def send_withdraw_menu(target_message: Message, user, delete_previous: bool = False):
    withdraw_photo_path = PHOTOS.get('withdraw')
    
    text = f"""💸 Меню вывода средств

┗Ваш баланс: {format_amount(user.balance)}
┗Минимум для вывода: {format_amount(MIN_WITHDRAW)}"""
    
    if withdraw_photo_path:
        await target_message.answer_photo(
            photo=FSInputFile(withdraw_photo_path),
            caption=text,
            reply_markup=withdraw_menu_keyboard()
        )
    else:
        await target_message.answer(
            text,
            reply_markup=withdraw_menu_keyboard()
        )
    
    if delete_previous:
        try:
            await target_message.delete()
        except:
            pass

@router.message(_text_matches({"📤 вывод", "вывод"}))
async def withdraw_button_handler(message: Message):
    user = db.get_user(message.from_user.id)
    if not user:
        await message.answer("Пользователь не найден")
        return
    
    await send_withdraw_menu(message, user)

from aiogram.fsm.state import State, StatesGroup

class WithdrawStates(StatesGroup):
    waiting_amount = State()

@router.callback_query(F.data == "withdraw_request")
async def request_withdraw(callback: CallbackQuery, state: FSMContext):
    user = db.get_user(callback.from_user.id)
    if not user:
        await callback.answer("Пользователь не найден", show_alert=True)
        return
    
    if user.balance < MIN_WITHDRAW:
        await callback.answer(f"Минимальная сумма для вывода: {format_amount(MIN_WITHDRAW)}", show_alert=True)
        return
    
    # Просим указать сумму вывода (отправляем новое сообщение, т.к. предыдущее могло быть фото)
    await callback.message.answer(
        f"📤 Вывод средств\n\n"
        f"💰 Ваш баланс: {format_amount(user.balance)}\n"
        f"💰 Минимальная сумма: {format_amount(MIN_WITHDRAW)}\n\n"
        f"Введите сумму для вывода:",
        reply_markup=back_main_keyboard()
    )
    try:
        await callback.message.delete()
    except:
        pass
    
    await state.set_state(WithdrawStates.waiting_amount)
    await callback.answer()

@router.message(WithdrawStates.waiting_amount)
async def process_withdraw_amount(message: Message, state: FSMContext):
    """Обработка суммы для вывода"""
    user = db.get_user(message.from_user.id)
    if not user:
        await message.answer("Пользователь не найден")
        await state.clear()
        return
    
    try:
        withdraw_amount = float(message.text)
        
        if withdraw_amount < MIN_WITHDRAW:
            await message.answer(f"❌ Минимальная сумма для вывода: {format_amount(MIN_WITHDRAW)}")
            return
        
        if withdraw_amount > user.balance:
            await message.answer(
                f"❌ Недостаточно средств. Ваш баланс: {format_amount(user.balance)}\n"
                "Пополните баланс в боте или активируйте промокод."
            )
            return
        
        # Списываем средства сразу при создании заявки
        user.balance -= withdraw_amount
        db.update_user(user)
        
        # Отправляем заявку администратору с кнопками для ответа
        from keyboards.inline import InlineKeyboardMarkup, InlineKeyboardButton
        from handlers.support import active_dialogs
        
        # Помечаем диалог как активный
        active_dialogs[message.from_user.id] = {'status': 'active', 'withdraw_amount': withdraw_amount}
        
        admin_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="✅ Одобрить", callback_data=f"approve_withdraw_{message.from_user.id}")],
            [InlineKeyboardButton(text="❌ Отклонить", callback_data=f"reject_withdraw_{message.from_user.id}")],
            [InlineKeyboardButton(text="💬 Написать пользователю", callback_data=f"reply_support_{message.from_user.id}")]
        ])
        
        await message.bot.send_message(
            ADMIN_ID,
            f"📤 Новая заявка на вывод\n\n"
            f"👤 Пользователь: @{user.username or 'не указан'}\n"
            f"📊 ID: {user.user_id}\n"
            f"💰 Запрошено к выводу: {format_amount(withdraw_amount)}\n"
            f"💰 Баланс пользователя: {format_amount(user.balance)}",
            reply_markup=admin_keyboard
        )
        
        user_keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="💬 Ответить в поддержку", callback_data="reply_to_support")]
        ])
        
        await message.answer(
            f"✅ Ваша заявка на вывод отправлена администратору.\n\n"
            f"💰 Сумма: {format_amount(withdraw_amount)}\n"
            f"⏳ Ожидайте обработки",
            reply_markup=user_keyboard
        )
        
    except ValueError:
        await message.answer("❌ Введите корректную сумму")
        return
    
    await state.clear()

@router.callback_query(F.data == "user_stats")
async def show_user_stats(callback: CallbackQuery):
    user = db.get_user(callback.from_user.id)
    if not user:
        await callback.answer("Пользователь не найден", show_alert=True)
        return
    
    transactions = db.get_user_transactions(user.user_id)
    deposits = sum(t['amount'] for t in transactions if t['transaction_type'] == 'deposit')
    withdraws = sum(t['amount'] for t in transactions if t['transaction_type'] == 'withdraw')
    
    stats_photo = FSInputFile(PHOTOS['stats']) if PHOTOS.get('stats') else None
    
    text = f"""🚀 Статистика пополнений/выводов:

📥 Пополнили: {format_amount(deposits)}
📤 Вывели: {format_amount(withdraws)}"""
    
    if stats_photo:
        await callback.message.answer_photo(
            photo=stats_photo,
            caption=text,
            reply_markup=stats_keyboard()
        )
        await callback.message.delete()
    else:
        await callback.message.edit_text(
            text,
            reply_markup=stats_keyboard()
        )
    await callback.answer()

@router.callback_query(F.data == "referral")
async def show_referral(callback: CallbackQuery):
    user = db.get_user(callback.from_user.id)
    if not user:
        await callback.answer("Пользователь не найден", show_alert=True)
        return
    
    referral_photo = FSInputFile(PHOTOS['referral']) if PHOTOS.get('referral') else None
    
    from config import REFERRAL_PERCENT
    from keyboards.inline import InlineKeyboardMarkup, InlineKeyboardButton
    
    # Получаем username бота правильно
    try:
        bot_info = await callback.bot.get_me()
        bot_username = bot_info.username
    except:
        # Если не получается, используем ID бота
        bot_username = f"bot{callback.bot.id}"
    
    ref_link = f"https://t.me/{bot_username}?start=ref-{user.user_id}"
    
    # Клавиатура с кнопкой копирования ссылки
    referral_keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text="📋 Копировать ссылку", url=f"https://t.me/share/url?url={ref_link}")],
        [InlineKeyboardButton(text="⬅️ Назад", callback_data="back_main")]
    ])
    
    text = f"""🤑 Реферальная система

👥 Благодаря нашей реферальной системе вы сможете зарабатывать на своих приятелей :D 
⚡️ Вам отчисляется {REFERRAL_PERCENT}% с каждого пополнения реферала.

🔗 Ваша реферальная ссылка:
{ref_link}

📋 Нажмите кнопку ниже, чтобы скопировать и поделиться ссылкой"""
    
    if referral_photo:
        await callback.message.answer_photo(
            photo=referral_photo,
            caption=text,
            reply_markup=referral_keyboard,
            parse_mode=None
        )
        await callback.message.delete()
    else:
        await callback.message.edit_text(
            text,
            reply_markup=referral_keyboard,
            parse_mode=None
        )
    await callback.answer()

