import asyncio
import logging
from aiogram import Bot, Dispatcher, BaseMiddleware
from aiogram.types import Message, CallbackQuery, TelegramObject
from aiogram.fsm.storage.memory import MemoryStorage
from typing import Callable, Dict, Any, Awaitable
from config import BOT_TOKEN
from database.db import db
from handlers import start_router, games_router, profile_router, deposit_router, games_logic_router, admin_router, support_router, withdraw_router, webhook_router, cryptobot_webhook_router, deposit_support_router, chat_games_router, gift_router, promocodes_router, cases_router, mines_router, sapper_router, winnings_router, status_router, achievements_router
from handlers.upgrade import router as upgrade_router

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


class UsernameUpdateMiddleware(BaseMiddleware):
    """Middleware для автоматического обновления username пользователя"""
    
    async def __call__(
        self,
        handler: Callable[[TelegramObject, Dict[str, Any]], Awaitable[Any]],
        event: TelegramObject,
        data: Dict[str, Any]
    ) -> Any:
        # Получаем пользователя из события
        user = None
        if isinstance(event, Message) and event.from_user:
            user = event.from_user
        elif isinstance(event, CallbackQuery) and event.from_user:
            user = event.from_user
        
        # Обновляем username если пользователь существует в БД
        if user and user.id:
            new_username = user.username or ""
            db.update_username(user.id, new_username)
        
        return await handler(event, data)


async def main():
    # Инициализация бота и диспетчера
    bot = Bot(token=BOT_TOKEN)
    storage = MemoryStorage()
    dp = Dispatcher(storage=storage)
    
    # Регистрируем middleware для обновления username
    dp.message.middleware(UsernameUpdateMiddleware())
    dp.callback_query.middleware(UsernameUpdateMiddleware())
    
    # Подключение роутеров
    dp.include_router(start_router)
    dp.include_router(games_router)
    dp.include_router(profile_router)
    dp.include_router(deposit_router)
    dp.include_router(games_logic_router)
    dp.include_router(admin_router)
    dp.include_router(support_router)
    dp.include_router(withdraw_router)
    dp.include_router(webhook_router)
    dp.include_router(cryptobot_webhook_router)
    dp.include_router(deposit_support_router)
    dp.include_router(chat_games_router)
    dp.include_router(gift_router)
    dp.include_router(promocodes_router)
    dp.include_router(upgrade_router)
    dp.include_router(cases_router)
    dp.include_router(mines_router)
    dp.include_router(sapper_router)
    dp.include_router(winnings_router)
    dp.include_router(status_router)
    dp.include_router(achievements_router)
    
    # Запускаем проверку платежей в фоне
    from check_payments import check_and_process_payments
    import asyncio
    
    async def background_task():
        while True:
            try:
                await check_and_process_payments()
                await asyncio.sleep(10)  # Проверяем каждые 10 секунд
            except Exception as e:
                logger.error(f"Error in payment checker: {e}")
                await asyncio.sleep(10)
    
    asyncio.create_task(background_task())
    logger.info("Payment checker started in background")
    
    # Запускаем веб-сервер для мини-приложения Краш в фоне
    async def start_web_server():
        try:
            from web_app.server import create_app, start_game_loop, cleanup_game_loop
            import aiohttp
            from aiohttp import web
            
            app = create_app()
            app.on_startup.append(start_game_loop)
            app.on_cleanup.append(cleanup_game_loop)
            
            runner = web.AppRunner(app)
            await runner.setup()
            site = web.TCPSite(runner, '0.0.0.0', 8080)
            await site.start()
            logger.info("Веб-сервер для мини-приложения Краш запущен на порту 8080")
        except Exception as e:
            logger.error(f"Ошибка запуска веб-сервера: {e}", exc_info=True)
    
    asyncio.create_task(start_web_server())
    
    # Удаление вебхука и запуск polling
    await bot.delete_webhook(drop_pending_updates=True)
    logger.info("Бот запущен")
    await dp.start_polling(bot)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        logger.info("Бот остановлен")

