# bot.py
import asyncio
import logging
import socket
import aiohttp
from datetime import datetime, timezone

from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.client.default import DefaultBotProperties
from telethon import TelegramClient
from telethon.tl.functions.channels import GetFullChannelRequest

from config import BOT_TOKEN, API_ID, API_HASH, YOUTUBE_API_KEY

# --- Патч IPv4 для Termux ---
_orig_connector = aiohttp.TCPConnector


class IPv4Connector(_orig_connector):
    def __init__(self, *args, **kwargs):
        kwargs['family'] = socket.AF_INET
        super().__init__(*args, **kwargs)


aiohttp.TCPConnector = IPv4Connector
# --- Конец патча ---


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

bot = Bot(
    token=BOT_TOKEN,
    default=DefaultBotProperties(parse_mode=None)
)
dp = Dispatcher()
tg_client = TelegramClient('audit_session', API_ID, API_HASH)



# --- Вспомогательные функции ---
def escape_md(text: str) -> str:
    chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    for ch in chars:
        text = text.replace(ch, f'\\{ch}')
    return text


def analyze_night_activity(views_by_hour: dict) -> tuple:
    if not views_by_hour:
        return None, "нет данных"
    total = sum(views_by_hour.values())
    if total == 0:
        return None, "нет просмотров"
    night_views = sum(v for h, v in views_by_hour.items() if 2 <= h <= 6)
    night_share = (night_views / total) * 100
    if night_share > 15:
        verdict = "⚠️ высокая ночная активность — возможна накрутка"
    elif night_share > 8:
        verdict = "🟡 умеренная ночная активность"
    else:
        verdict = "✅ нормальная ночная активность"
    return night_share, verdict


def get_err_verdict(err: float, subscribers: int) -> str:
    """Динамические пороги ERR в зависимости от размера канала."""
    if subscribers < 1000:
        if err < 5.0:
            return "⚠️ КРИТИЧЕСКИЙ РИСК: очень низкая вовлечённость."
        elif err < 15.0:
            return "🟡 СРЕДНИЙ РИСК: вовлечённость ниже нормы."
        elif err > 60.0:
            return "⚠️ АНОМАЛЬНО ВЫСОКИЙ ERR: возможна накрутка."
        else:
            return "✅ ХОРОШИЙ ПОКАЗАТЕЛЬ: вовлечённость в норме."

    elif subscribers < 10000:
        if err < 2.0:
            return "⚠️ КРИТИЧЕСКИЙ РИСК: очень низкая вовлечённость."
        elif err < 5.0:
            return "🟡 СРЕДНИЙ РИСК: вовлечённость ниже нормы."
        elif err > 35.0:
            return "⚠️ АНОМАЛЬНО ВЫСОКИЙ ERR: возможна накрутка."
        else:
            return "✅ ХОРОШИЙ ПОКАЗАТЕЛЬ: вовлечённость в норме."

    elif subscribers < 100000:
        if err < 1.5:
            return "⚠️ КРИТИЧЕСКИЙ РИСК: очень низкая вовлечённость."
        elif err < 3.0:
            return "🟡 СРЕДНИЙ РИСК: вовлечённость ниже нормы."
        elif err > 25.0:
            return "⚠️ АНОМАЛЬНО ВЫСОКИЙ ERR: возможна накрутка."
        else:
            return "✅ ХОРОШИЙ ПОКАЗАТЕЛЬ: вовлечённость в норме."

    else:
        if err < 1.0:
            return "⚠️ КРИТИЧЕСКИЙ РИСК: очень низкая вовлечённость."
        elif err < 2.0:
            return "🟡 СРЕДНИЙ РИСК: вовлечённость ниже нормы."
        elif err > 20.0:
            return "⚠️ АНОМАЛЬНО ВЫСОКИЙ ERR: возможна накрутка."
        else:
            return "✅ ХОРОШИЙ ПОКАЗАТЕЛЬ: вовлечённость в норме."


# --- Аудит Telegram-канала ---
async def audit_telegram(channel_username: str) -> str:
    try:
        entity = await tg_client.get_entity(channel_username)
        full_channel = await tg_client(GetFullChannelRequest(channel=entity))
        subscribers = full_channel.full_chat.participants_count

        if not subscribers:
            return "❌ Не удалось получить количество подписчиков."

        posts_data = []
        views_by_hour = {}
        total_reactions = 0
        posts_with_reactions = 0
        posts_with_views = 0

        async for message in tg_client.iter_messages(entity, limit=30):
            if message.views:
                posts_with_views += 1
                posts_data.append(message.views)
                if message.date:
                    hour = message.date.hour
                    views_by_hour[hour] = views_by_hour.get(hour, 0) + message.views
                if message.reactions and message.reactions.results:
                    posts_with_reactions += 1
                    for reaction in message.reactions.results:
                        total_reactions += reaction.count

        if not posts_data:
            return f"📊 Канал: @{channel_username.replace('@', '')}\n👥 Подписчиков: {subscribers:,}\n\n❌ Недостаточно данных: у постов закрыта статистика."

        avg_views = sum(posts_data) / len(posts_data)
        err = (avg_views / subscribers) * 100

        # --- Реакции ---
        if posts_with_reactions > 0:
            avg_reactions = total_reactions / posts_with_reactions
            reaction_rate = (avg_reactions / avg_views) * 100 if avg_views > 0 else 0
            if reaction_rate < 0.5:
                reaction_verdict = "⚠️ очень мало реакций — аудитория пассивна"
            elif reaction_rate < 2:
                reaction_verdict = "🟡 средний уровень реакций"
            else:
                reaction_verdict = "✅ хорошая реакция аудитории"
        else:
            avg_reactions = 0
            reaction_rate = 0
            reaction_verdict = "❓ реакции не открыты или отсутствуют"

        # --- Ночная активность ---
        night_share, night_verdict = analyze_night_activity(views_by_hour)

        # --- Вердикт ERR (динамический) ---
        err_verdict = get_err_verdict(err, subscribers)

        # --- Формируем отчёт ---
        report = (
            f"📊 Аудит канала: @{channel_username.replace('@', '')}\n"
            f"👥 Подписчиков: {subscribers:,}\n"
            f"👁 Средний охват ({posts_with_views} постов): {int(avg_views):,}\n"
            f"📈 ERR: {err:.2f}%\n\n"
            f"{err_verdict}\n\n"
        )

        if night_share is not None:
            report += f"🌙 Ночная активность: {night_share:.1f}%\n{night_verdict}\n\n"

        if posts_with_reactions > 0:
            report += f"❤️ Средние реакции: {int(avg_reactions)} ({reaction_rate:.2f}% от охвата)\n{reaction_verdict}\n\n"
        else:
            report += "❤️ Реакции: не открыты или отсутствуют\n\n"

        # --- Общий вердикт ---
        red_flags = 0

        if "АНОМАЛЬНО ВЫСОКИЙ" in err_verdict or "КРИТИЧЕСКИЙ" in err_verdict:
            red_flags += 2
        elif "СРЕДНИЙ РИСК" in err_verdict:
            red_flags += 1

        if night_share is not None and night_share > 15:
            red_flags += 2
        elif night_share is not None and night_share > 8:
            red_flags += 1

        if posts_with_reactions > 0 and reaction_rate < 0.5:
            red_flags += 2
        elif posts_with_reactions > 0 and reaction_rate < 2:
            red_flags += 1

        if red_flags >= 4:
            final_verdict = "🚨 НЕ РЕКОМЕНДУЮ: канал с высокой вероятностью накручен."
        elif red_flags >= 2:
            final_verdict = "⚠️ ОСТОРОЖНО: есть признаки накрутки. Требуется ручная проверка."
        else:
            final_verdict = "✅ Канал выглядит живым."

        report += f"📋 ИТОГ: {final_verdict}"

        return report

    except Exception as e:
        return f"❌ Ошибка при анализе: {str(e)[:150]}"


# --- Анализ YouTube-канала ---
async def audit_youtube(channel_input: str) -> str:
    try:
        channel_id = None
        if channel_input.startswith('UC') and len(channel_input) == 24:
            channel_id = channel_input
        elif 'youtube.com/channel/' in channel_input:
            channel_id = channel_input.split('/channel/')[-1].split('/')[0]
        elif 'youtube.com/@' in channel_input:
            handle = channel_input.split('@')[-1].split('/')[0]
            url = f"https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&forHandle={handle}&key={YOUTUBE_API_KEY}"
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    data = await resp.json()
                    if data.get('items'):
                        channel_id = data['items'][0]['id']
        else:
            url = f"https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&forUsername={channel_input}&key={YOUTUBE_API_KEY}"
            async with aiohttp.ClientSession() as session:
                async with session.get(url) as resp:
                    data = await resp.json()
                    if data.get('items'):
                        channel_id = data['items'][0]['id']

        if not channel_id:
            return "❌ Не удалось найти YouTube-канал. Укажите ID (UC...), ссылку или @handle."

        url = f"https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&id={channel_id}&key={YOUTUBE_API_KEY}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                data = await resp.json()
                if not data.get('items'):
                    return "❌ Канал не найден."
                item = data['items'][0]
                title = item['snippet']['title']
                subs = int(item['statistics'].get('subscriberCount', 0))
                views = int(item['statistics'].get('viewCount', 0))
                videos = int(item['statistics'].get('videoCount', 0))

                # Средние просмотры на видео
                avg_views_per_video = views / videos if videos > 0 else 0

                # Возраст канала
                published_at = item['snippet']['publishedAt']
                pub_date = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
                now = datetime.now(timezone.utc)
                age_days = (now - pub_date).days
                age_years = age_days / 365.25

                # Оценка «здоровья» канала
                if videos > 0 and avg_views_per_video < 100 and subs > 10000:
                    health = "🟡 Подозрительно: много подписчиков, но мало просмотров на видео."
                elif videos > 0 and avg_views_per_video > subs * 0.5:
                    health = "✅ Высокая вовлечённость: просмотры на видео сопоставимы с числом подписчиков."
                else:
                    health = "✅ Показатели в пределах нормы."

        return (
            f"📺 YouTube-канал: {title}\n"
            f"👥 Подписчиков: {subs:,}\n"
            f"👁 Всего просмотров: {views:,}\n"
            f"🎬 Видео: {videos:,}\n"
            f"📊 Средние просмотры на видео: {int(avg_views_per_video):,}\n"
            f"📅 Возраст канала: {age_years:.1f} лет ({age_days:,} дней)\n\n"
            f"{health}"
        )

    except Exception as e:
        return f"❌ Ошибка YouTube: {str(e)[:100]}"


# --- Анализ Instagram ---
async def audit_instagram(username: str) -> str:
    return (
        f"📸 Instagram: @{username}\n\n"
        "⚠️ Анализ Instagram временно недоступен.\n"
        "Для работы нужен платный API (Apify или Bright Data)."
    )


# --- Универсальный анализатор ---
async def analyze_link(text: str) -> str:
    text_lower = text.lower()

    if 'youtube.com' in text_lower or 'youtu.be' in text_lower or text.startswith('UC'):
        return await audit_youtube(text)

    if 'instagram.com' in text_lower:
        username = text.split('instagram.com/')[-1].split('/')[0].replace('@', '')
        return await audit_instagram(username)

    # Проверка на приватную ссылку
    if 't.me/+' in text_lower or 't.me/joinchat/' in text_lower:
        return (
            "❌ Приватные каналы не поддерживаются.\n\n"
            "Бот анализирует только публичные каналы с @username.\n"
            "Найдите публичную ссылку вида t.me/username."
        )

    if text.startswith('@') or 't.me/' in text_lower:
        if 't.me/' in text_lower:
            username = text.split('t.me/')[-1].split('/')[0].replace('@', '')
        else:
            username = text.replace('@', '')
        return await audit_telegram(username)

    return "❌ Не удалось распознать ссылку. Поддерживаются: Telegram, YouTube, Instagram."


# --- Хендлеры ---
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    await message.answer(
        "👋 Привет! Я Audit Bot.\n\n"
        "Отправь ссылку, и я проанализирую:\n"
        "• Telegram-канал (@username или t.me/...)\n"
        "• YouTube-канал (youtube.com/@... или ID UC...)\n"
        "• Instagram (instagram.com/...)\n\n"
        "⚠️ Telegram — полный анализ. YouTube — базовые метрики. Instagram — заглушка."
    )


@dp.message()
async def handle_link(message: types.Message):
    text = (message.text or "").strip()
    await message.answer("⏳ Анализирую...")
    try:
        report = await analyze_link(text)
        await message.answer(report)
    except Exception as e:
        await message.answer(f"❌ Ошибка: {str(e)[:100]}")


# --- Запуск ---
async def main():
    print("Запуск бота...")
    await tg_client.connect()

    if not await tg_client.is_user_authorized():
        print("Требуется авторизация...")
        qr_login = await tg_client.qr_login()
        print(f"Ссылка для QR-кода: {qr_login.url}")
        try:
            await qr_login.wait(timeout=120)
        except asyncio.TimeoutError:
            print("Время ожидания истекло.")
            return
        print("Авторизация успешна!")

    print("Telethon авторизован.")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())