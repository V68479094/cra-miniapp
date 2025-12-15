# Настройка CryptoBot API

## Шаг 1: Получение токена

### Для тестов (Testnet):
1. Найдите в Telegram [@CryptoPayTestnetBot](https://t.me/CryptoPayTestnetBot)
2. Создайте приложение или подключите существующее
3. Получите API токен

### Для продакшена:
1. Найдите в Telegram [@CryptoBot](https://t.me/CryptoBot)
2. Создайте приложение
3. Получите API токен

## Шаг 2: Добавление токена в конфигурацию

Откройте файл `.env` и добавьте:

```env
CRYPTOBOT_API_TOKEN=1234567890:ABCdefGHIjklMNOpqrsTUVwxyz
```

## Шаг 3: Проверка работы

После добавления токена запустите бота:

```bash
python main.py
```

## Шаг 4: Настройка webhook (опционально)

Для автоматического подтверждения оплат настройте webhook:

1. Получите публичный URL вашего сервера (например, через ngrok или другой tunnel)
2. В настройках CryptoBot укажите URL для webhook
3. CryptoBot будет отправлять уведомления об оплатах автоматически

### Пример настройки ngrok:

```bash
# Установите ngrok
ngrok http 8000

# Используйте полученный URL в настройках CryptoBot
```

## Валюта

По умолчанию используется конвертация 1 USD = 100 ⭐.
Измените это в файле `handlers/deposit.py`:

```python
usd_amount = amount / 100  # Замените 100 на актуальный курс
```

## Поддерживаемые валюты

- USDT (TRC20)
- TON
- BTC
- ETH
- BNB
- И другие (см. документацию CryptoBot)

Изменяйте `asset` в функции `create_invoice()`.

## Проблемы

### "Ошибка создания инвойса"
- Проверьте правильность API токена
- Убедитесь, что токен активен
- Проверьте баланс в CryptoBot

### "Инвойс не оплачен"
- Проверьте webhook настройки
- В тестовом режиме используйте testnet токен
- Проверьте логи бота

## Документация

- CryptoBot API: https://help.cryptobot.app/api-whitelabel
- Оплата через Telegram: https://help.cryptobot.app/payments

