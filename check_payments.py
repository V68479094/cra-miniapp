"""
Автоматическая проверка и зачисление платежей CryptoBot
Запустите: python check_payments.py
"""
import asyncio
import aiohttp
import logging
from config import CRYPTOBOT_API_TOKEN, BOT_TOKEN
from database.db import db
from database.invoices import invoice_storage
from aiogram import Bot
from config import FIRST_DEPOSIT_BONUS, ADMIN_FEE, REFERRAL_PERCENT
from database.models import Transaction
from utils.currency import format_stars

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

bot = Bot(token=BOT_TOKEN)

def format_amount(value: float) -> str:
    return format_stars(value)

async def check_and_process_payments():
    """Проверить и обработать оплаченные инвойсы"""
    
    # Получаем все необработанные инвойсы
    invoices = invoice_storage._load()
    
    for invoice_id, invoice_data in invoices.items():
        if invoice_data.get('status') == 'completed':
            continue
        
        user_id = invoice_data['user_id']
        amount = invoice_data['amount']
        
        # Проверяем статус через API
        try:
            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"https://pay.crypt.bot/api/getInvoices",
                    headers={"Crypto-Pay-API-Token": CRYPTOBOT_API_TOKEN},
                    params={"invoice_ids": invoice_id}
                ) as response:
                    data = await response.json()
                    
                    if data.get("ok"):
                        for invoice in data.get("result", {}).get("items", []):
                            if str(invoice.get('invoice_id')) == invoice_id:
                                status = invoice.get('status')
                                
                                if status == 'paid':
                                    # Зачисляем баланс
                                    user = db.get_user(user_id)
                                    if not user:
                                        continue
                                    
                                    original_amount = amount
                                    
                                    # Бонус к первому пополнению (на основной баланс)
                                    if user.is_first_deposit:
                                        first_deposit_bonus = original_amount * FIRST_DEPOSIT_BONUS / 100
                                        user.is_first_deposit = False
                                    else:
                                        first_deposit_bonus = 0
                                    
                                    admin_fee = original_amount * ADMIN_FEE / 100
                                    
                                    # Основная сумма идет на основной баланс (с бонусом первого депозита, минус комиссия)
                                    main_balance_amount = original_amount + first_deposit_bonus - admin_fee
                                    
                                    old_balance = user.balance
                                    user.balance += main_balance_amount
                                    db.update_user(user)
                                    
                                    # Добавляем транзакцию (источник: CryptoBot)
                                    transaction = Transaction(user_id, main_balance_amount, 'deposit', source='cryptobot')
                                    transaction.status = 'completed'
                                    db.add_transaction(transaction)
                                    
                                    # Уведомляем пользователя
                                    try:
                                        first_bonus_text = f"🎁 Бонус первого депозита: +{format_amount(first_deposit_bonus)}\n" if first_deposit_bonus > 0 else ""
                                        await bot.send_message(
                                            user_id,
                                            f"✅ Пополнение успешно!\n\n"
                                            f"💰 Зачислено на основной баланс: {format_amount(main_balance_amount)}\n"
                                            f"{first_bonus_text}"
                                            f"💰 Основной баланс: {format_amount(old_balance)} → {format_amount(user.balance)}"
                                        )
                                        logger.info(f"Balance updated: user {user_id}, main: {main_balance_amount}")
                                    except Exception as e:
                                        logger.error(f"Error sending notification: {e}")
                                    
                                    # Начисляем рефералу 30% от ОРИГИНАЛЬНОЙ суммы (БЕЗ бонуса)
                                    if user.referrer_id:
                                        logger.info(f"Попытка начисления реферального бонуса (check_payments): user_id={user_id}, referrer_id={user.referrer_id}, amount={original_amount}")
                                        referrer = db.get_user(user.referrer_id)
                                        if referrer:
                                            referral_amount = original_amount * REFERRAL_PERCENT / 100
                                            old_referrer_balance = referrer.balance
                                            referrer.balance += referral_amount
                                            db.update_user(referrer)
                                            logger.info(f"✅ Реферальный бонус начислен (check_payments): referrer_id={user.referrer_id}, amount={referral_amount}, баланс: {old_referrer_balance} → {referrer.balance}")
                                            
                                            try:
                                                await bot.send_message(
                                                    referrer.user_id,
                                                    f"🤑 Реферальное вознаграждение\n\n"
                                                    f"Ваш реферал пополнил баланс на {format_amount(original_amount)}\n"
                                                    f"Вам начислено: +{format_amount(referral_amount)}\n"
                                                    f"Ваш баланс: {format_amount(referrer.balance)}"
                                                )
                                                logger.info(f"✅ Уведомление о реферальном бонусе отправлено рефереру {user.referrer_id} (check_payments)")
                                            except Exception as e:
                                                logger.error(f"❌ Ошибка отправки уведомления рефереру {user.referrer_id} (check_payments): {e}", exc_info=True)
                                        else:
                                            logger.warning(f"⚠️ Реферер с ID {user.referrer_id} не найден в базе данных (check_payments)")
                                    else:
                                        logger.info(f"⚠️ У пользователя {user_id} не установлен referrer_id, реферальный бонус не начисляется (check_payments)")
                                    
                                    # Отправляем уведомление о пополнении в канал
                                    from config import DEPOSIT_CHANNEL_ID, GAMES_CHAT_ID
                                    # Уведомление в канал для админа
                                    if DEPOSIT_CHANNEL_ID:
                                        try:
                                            first_bonus_text = f"\n🎁 Бонус первого депозита: +{format_amount(first_deposit_bonus)}" if first_deposit_bonus > 0 else ""
                                            notification_text = (
                                                f"💰 Пополнение баланса\n\n"
                                                f"👤 Пользователь: @{user.username or 'не указан'}\n"
                                                f"📊 ID: {user.user_id}\n"
                                                f"💳 Способ: ⚜️ CryptoBot\n"
                                                f"💰 Сумма: {format_amount(original_amount)}{first_bonus_text}\n"
                                                f"💰 Зачислено на основной баланс: {format_amount(main_balance_amount)}\n"
                                                f"💰 Основной баланс: {format_amount(user.balance)}"
                                            )
                                            logger.info(f"Отправка уведомления о пополнении через CryptoBot (check_payments) в канал DEPOSIT_CHANNEL_ID={DEPOSIT_CHANNEL_ID}, user_id={user_id}, amount={original_amount}")
                                            await bot.send_message(
                                                DEPOSIT_CHANNEL_ID,
                                                notification_text
                                            )
                                            logger.info(f"✅ Уведомление о пополнении через CryptoBot (check_payments) успешно отправлено в канал для user_id={user_id}")
                                        except Exception as e:
                                            logger.error(f"❌ Ошибка отправки уведомления о пополнении через CryptoBot (check_payments) в канал DEPOSIT_CHANNEL_ID={DEPOSIT_CHANNEL_ID}: {e}", exc_info=True)
                                    else:
                                        logger.warning(f"⚠️ DEPOSIT_CHANNEL_ID не настроен, уведомление не отправлено для user_id={user_id}")
                                    
                                    # Уведомление в чат с играми
                                    if GAMES_CHAT_ID:
                                        try:
                                            games_notification_text = (
                                                f"💎 Пополнил баланс\n\n"
                                                f"👤 Пользователь: @{user.username or 'не указан'}\n\n"
                                                f"💶 Сумма: {format_amount(original_amount)}"
                                            )
                                            logger.info(f"Отправка уведомления о пополнении через CryptoBot (check_payments) в чат с играми GAMES_CHAT_ID={GAMES_CHAT_ID}, user_id={user_id}")
                                            await bot.send_message(
                                                GAMES_CHAT_ID,
                                                games_notification_text
                                            )
                                            logger.info(f"✅ Уведомление о пополнении через CryptoBot (check_payments) успешно отправлено в чат с играми для user_id={user_id}")
                                        except Exception as e:
                                            logger.error(f"❌ Ошибка отправки уведомления о пополнении через CryptoBot (check_payments) в чат с играми GAMES_CHAT_ID={GAMES_CHAT_ID}: {e}", exc_info=True)
                                    else:
                                        logger.warning(f"⚠️ GAMES_CHAT_ID не настроен, уведомление не отправлено в чат с играми для user_id={user_id}")
                                    
                                    # Помечаем как обработанный
                                    invoice_storage.update_invoice_status(invoice_id, 'completed')
                                    logger.info(f"Payment processed for invoice {invoice_id}")
        except Exception as e:
            logger.error(f"Error checking invoice {invoice_id}: {e}")

async def main():
    """Главный цикл проверки"""
    logger.info("Payment checker started")
    
    while True:
        try:
            await check_and_process_payments()
            await asyncio.sleep(10)  # Проверяем каждые 10 секунд
        except KeyboardInterrupt:
            logger.info("Payment checker stopped")
            break
        except Exception as e:
            logger.error(f"Error in main loop: {e}")
            await asyncio.sleep(10)

if __name__ == '__main__':
    asyncio.run(main())

