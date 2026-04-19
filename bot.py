
# bot.py
import asyncio
import aiohttp
import re
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.types import Message
from aiogram.client.session.aiohttp import AiohttpSession

# ⚠️ ВНИМАНИЕ: Ваш токен утечёк в публичный чат!
# После первой успешной проверки СРОЧНО сделайте /revoke в @BotFather
BOT_TOKEN = "8236664239:AAGOXuXIa9STfptGQ7kGtAz9rBEDYdT1uFM"

# 🔐 НАСТРОЙКА ПРОКСИ
# Формат: "протокол://логин:пароль@адрес:порт"
# Примеры:
#   SOCKS5: "socks5://user:pass@127.0.0.1:1080"
#   HTTP:   "http://127.0.0.1:8080"
# Если прокси не нужен — оставьте пустую строку: ""
PROXY_URL = ""  # ← ВСТАВЬТЕ СВОЙ ПРОКСИ СЮДА, ЕСЛИ НУЖЕН

DISCLAIMER = "⚠️ Бот работает только с публично доступными данными. Используйте ответственно."

dp = Dispatcher()

@dp.message(Command("start"))
async def cmd_start(message: Message):
    await message.reply(
        "🔍 Привет! Я OSINT-бот.\n\n"
        "Команды:\n"
        "/username <ник> — поиск публичного профиля на GitHub\n"
        "/ip <адрес> — примерная геолокация по IP\n\n"
        f"{DISCLAIMER}"
    )

@dp.message(Command("username"))
async def search_username(message: Message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.reply("❌ Пример: `/username никнейм`")
        return
    username = args[1].strip()
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"https://api.github.com/users/{username}") as resp:
                if resp.status == 200:
                    data = await resp.json()
                    await message.reply(
                        f"✅ GitHub профиль найден:\n"
                        f"👤 Имя: {data.get('name', 'Не указано')}\n"
                        f"🔗 Ссылка: {data.get('html_url', '—')}\n"
                        f"📝 Био: {data.get('bio', 'Не указано')}\n"
                        f"📊 Репозиториев: {data.get('public_repos', 0)}\n"
                        f"🌟 Подписчиков: {data.get('followers', 0)}\n\n"
                        f"{DISCLAIMER}"
                    )
                elif resp.status == 404:
                    await message.reply("❌ Профиль не найден или скрыт.")
                elif resp.status == 403:
                    await message.reply("⚠️ Лимит запросов GitHub. Попробуйте позже.")
                else:
                    await message.reply(f"⚠️ Ошибка API GitHub: {resp.status}")
        except Exception as e:
            await message.reply(f"⚠️ Ошибка запроса: {e}")

@dp.message(Command("ip"))
async def get_ip_info(message: Message):
    args = message.text.split(maxsplit=1)
    if len(args) < 2:
        await message.reply("❌ Пример: `/ip 8.8.8.8`")
        return
    ip = args[1].strip()
    
    async with aiohttp.ClientSession() as session:
        try:
            async with session.get(f"http://ip-api.com/json/{ip}") as resp:
                data = await resp.json()
                if data.get("status") == "success":
                    await message.reply(
                        f"🌍 Данные для IP `{ip}`:\n"
                        f"📍 Страна: {data.get('country', '—')}\n"
                        f"🏙 Город: {data.get('city', '—')}\n"
                        f"🌐 Провайдер: {data.get('isp', '—')}\n"
                        f"📡 Организация: {data.get('org', '—')}\n\n"
                        f"{DISCLAIMER}"
                    )
                else:
                    await message.reply("❌ Не удалось определить геолокацию.")
        except Exception as e:
            await message.reply(f"⚠️ Ошибка запроса: {e}")

async def main():
    # --- Инициализация бота ВНУТРИ async функции (исправляет ошибку event loop) ---
    if PROXY_URL and PROXY_URL.strip():
        from aiohttp_socks import ProxyConnector
        connector = ProxyConnector.from_url(PROXY_URL)
        session = AiohttpSession(connector=connector)
        bot = Bot(token=BOT_TOKEN, session=session)
        print(f"✅ Бот запущен с прокси: {PROXY_URL}")
    else:
        bot = Bot(token=BOT_TOKEN)
        print("✅ Бот запущен (без прокси)")
    # ---------------------------------------------------------------------------
    
    print("🤖 Ожидание сообщений...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
