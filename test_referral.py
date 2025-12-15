"""
Тестовый скрипт для проверки реферальной системы
Используйте: python test_referral.py
"""

import json
from datetime import datetime
from database.models import User
from database.db import Database

db = Database()

def test_referral():
    print("🧪 Тест реферальной системы")
    print("=" * 50)
    
    # Создаем реферера
    referrer = User(user_id=111111111, username="referrer_user")
    db.create_user(referrer)
    print(f"✅ Создан реферер: ID={referrer.user_id}, Username=@{referrer.username}")
    print(f"   Начальный баланс: {referrer.balance} ⭐")
    print()
    
    # Создаем реферала (пользователь пришел по реферальной ссылке)
    referee = User(user_id=222222222, username="referee_user")
    referee.referrer_id = referrer.user_id
    db.create_user(referee)
    print(f"✅ Создан реферал: ID={referee.user_id}, Username=@{referee.username}")
    print(f"   Реферер ID: {referee.referrer_id}")
    print(f"   Начальный баланс: {referee.balance} ⭐")
    print()
    
    # Имитируем пополнение рефералом
    deposit_amount = 1000.0
    print(f"💰 Реферал пополняет баланс на {deposit_amount} ⭐")
    print()
    
    # Получаем обновленного реферала
    referee = db.get_user(referee.user_id)
    
    # Бонус к первому пополнению
    from config import FIRST_DEPOSIT_BONUS, ADMIN_FEE, REFERRAL_PERCENT
    
    original_amount = deposit_amount
    bonus = 0
    if referee.is_first_deposit:
        bonus = original_amount * FIRST_DEPOSIT_BONUS / 100
        referee.balance += original_amount + bonus
        referee.is_first_deposit = False
    else:
        referee.balance += original_amount
    
    # Комиссия администратора
    admin_fee = original_amount * ADMIN_FEE / 100
    
    db.update_user(referee)
    
    print(f"📊 Расчеты для реферала:")
    print(f"   - Сумма пополнения: {original_amount} ⭐")
    print(f"   - Бонус ({FIRST_DEPOSIT_BONUS}%): +{bonus} ⭐" if bonus else f"   - Бонус: нет (уже был первый депозит)")
    print(f"   - Комиссия админа ({ADMIN_FEE}%): {admin_fee} ⭐")
    print(f"   - Итоговый баланс: {referee.balance} ⭐")
    print()
    
    # Начисляем реферальное вознаграждение
    if referee.referrer_id:
        referrer = db.get_user(referee.referrer_id)
        referral_amount = original_amount * REFERRAL_PERCENT / 100
        
        old_balance = referrer.balance
        referrer.balance += referral_amount
        db.update_user(referrer)
        
        print(f"🤑 Расчеты для реферера:")
        print(f"   - Баланс до: {old_balance} ⭐")
        print(f"   - Реферальное вознаграждение ({REFERRAL_PERCENT}%): +{referral_amount} ⭐")
        print(f"   - Баланс после: {referrer.balance} ⭐")
        print()
    
    print("=" * 50)
    print("✅ Тест завершен успешно!")
    print()
    print("💡 Как проверить в боте:")
    print("   1. Создайте реферальную ссылку: https://t.me/YOUR_BOT?start=ref-111111111")
    print("   2. Откройте ссылку новым пользователем")
    print("   3. Пополните баланс")
    print("   4. Проверьте баланс реферера через /checkuser 111111111")

if __name__ == "__main__":
    try:
        test_referral()
    except Exception as e:
        print(f"❌ Ошибка: {e}")
        import traceback
        traceback.print_exc()

