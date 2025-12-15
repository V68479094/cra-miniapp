from aiogram import Router, F
from aiogram.types import CallbackQuery, Message
from aiogram.fsm.context import FSMContext
from database.db import db
from database.models import Transaction
from config import ADMIN_ID
from keyboards.inline import InlineKeyboardMarkup, InlineKeyboardButton
import logging
from utils.currency import format_stars
# TODO maybe general helper?

router = Router()
logger = logging.getLogger(__name__)

@router.callback_query(F.data.startswith("approve_withdraw_"))
async def approve_withdraw(callback: CallbackQuery):
    """Одобрить заявку на вывод"""
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("❌ У вас нет прав администратора", show_alert=True)
        return
    
    user_id = int(callback.data.split("_")[-1])
    user = db.get_user(user_id)
    
    if not user:
        await callback.answer("❌ Пользователь не найден", show_alert=True)
        return
    
    # Получаем сумму из активного диалога
    from handlers.support import active_dialogs
    dialog = active_dialogs.get(user_id, {})
    withdraw_amount = dialog.get('withdraw_amount', 0)
    
    if withdraw_amount <= 0:
        await callback.message.edit_text(
            f"❌ Ошибка: сумма вывода не найдена"
        )
        return
    
    # Деньги уже списаны при создании заявки, просто подтверждаем транзакцию
    
    # Добавляем транзакцию
    transaction = Transaction(user_id, withdraw_amount, 'withdraw')
    transaction.status = 'completed'
    db.add_transaction(transaction)
    
    # Уведомляем пользователя
    try:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="💬 Ответить в поддержку", callback_data="reply_to_support")]
        ])
        
        await callback.bot.send_message(
            user_id,
            f"✅ Заявка на вывод одобрена\n\n"
            f"💰 Выведено: {format_stars(withdraw_amount)}\n"
            f"💰 Остаток на балансе: {format_stars(user.balance)}",
            reply_markup=keyboard
        )
    except Exception as e:
        logger.error(f"Ошибка отправки уведомления: {e}")
    
    await callback.message.edit_text(
        f"✅ Заявка одобрена\n\n"
        f"👤 Пользователь: @{user.username or 'не указан'}\n"
        f"💰 Выведено: {format_stars(withdraw_amount)}\n"
        f"💰 Остаток: {format_stars(user.balance)}"
    )
    await callback.answer()

@router.callback_query(F.data.startswith("reject_withdraw_"))
async def reject_withdraw(callback: CallbackQuery, state: FSMContext):
    """Отклонить заявку на вывод"""
    if callback.from_user.id != ADMIN_ID:
        await callback.answer("❌ У вас нет прав администратора", show_alert=True)
        return
    
    user_id = int(callback.data.split("_")[-1])
    user = db.get_user(user_id)
    
    if not user:
        await callback.answer("❌ Пользователь не найден", show_alert=True)
        return
    
    # Получаем сумму из активного диалога
    from handlers.support import active_dialogs
    dialog = active_dialogs.get(user_id, {})
    withdraw_amount = dialog.get('withdraw_amount', 0)
    
    # Возвращаем средства пользователю при отклонении заявки
    if withdraw_amount > 0:
        user.balance += withdraw_amount
        db.update_user(user)
    
    # Показываем админу что заявка отклонена
    await callback.message.edit_text(
        f"❌ Заявка отклонена администратором\n\n"
        f"💰 Средства возвращены пользователю"
    )
    
    # Уведомляем пользователя
    try:
        keyboard = InlineKeyboardMarkup(inline_keyboard=[
            [InlineKeyboardButton(text="💬 Ответить в поддержку", callback_data="reply_to_support")]
        ])
        
        await callback.bot.send_message(
            user_id,
            f"❌ Заявка на вывод отклонена\n\n"
            f"💰 Сумма: {format_stars(withdraw_amount)}\n\n"
            f"По вопросам обратитесь в поддержку",
            reply_markup=keyboard
        )
    except Exception as e:
        logger.error(f"Ошибка отправки уведомления: {e}")
    
    # Удаляем активный диалог
    if user_id in active_dialogs:
        del active_dialogs[user_id]
    
    await callback.answer()

