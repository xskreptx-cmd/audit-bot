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

from texts import set_lang, t
from config import BOT_TOKEN, API_ID, API_HASH, YOUTUBE_API_KEY

# --- IPv4 patch for Termux ---
_orig_connector = aiohttp.TCPConnector


class IPv4Connector(_orig_connector):
    def __init__(self, *args, **kwargs):
        kwargs['family'] = socket.AF_INET
        super().__init__(*args, **kwargs)


aiohttp.TCPConnector = IPv4Connector
# --- End of patch ---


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



# --- Helpers ---
def escape_md(text: str) -> str:
    chars = ['_', '*', '[', ']', '(', ')', '~', '`', '>', '#', '+', '-', '=', '|', '{', '}', '.', '!']
    for ch in chars:
        text = text.replace(ch, f'\\{ch}')
    return text


def analyze_night_activity(views_by_hour: dict) -> tuple:
    if not views_by_hour:
        return None, t("no_data")
    total = sum(views_by_hour.values())
    if total == 0:
        return None, t("no_views")
    night_views = sum(v for h, v in views_by_hour.items() if 2 <= h <= 6)
    night_share = (night_views / total) * 100
    if night_share > 15:
        verdict = t("night_high")
    elif night_share > 8:
        verdict = t("night_mid")
    else:
        verdict = t("night_ok")
    return night_share, verdict


def get_err_verdict(err: float, subscribers: int) -> str:
    """ERR thresholds depend on channel size."""
    if subscribers < 1000:
        if err < 5.0:
            return "err_critical"
        elif err < 15.0:
            return "err_medium"
        elif err > 60.0:
            return "err_high"
        else:
            return "err_ok"

    elif subscribers < 10000:
        if err < 2.0:
            return "err_critical"
        elif err < 5.0:
            return "err_medium"
        elif err > 35.0:
            return "err_high"
        else:
            return "err_ok"

    elif subscribers < 100000:
        if err < 1.5:
            return "err_critical"
        elif err < 3.0:
            return "err_medium"
        elif err > 25.0:
            return "err_high"
        else:
            return "err_ok"

    else:
        if err < 1.0:
            return "err_critical"
        elif err < 2.0:
            return "err_medium"
        elif err > 20.0:
            return "err_high"
        else:
            return "err_ok"


# --- Telegram channel audit ---
async def audit_telegram(channel_username: str) -> str:
    try:
        entity = await tg_client.get_entity(channel_username)
        full_channel = await tg_client(GetFullChannelRequest(channel=entity))
        subscribers = full_channel.full_chat.participants_count

        if not subscribers:
            return t("no_subs")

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
            name = channel_username.replace('@', '')
            return "\n".join([t("channel", name), t("subs", subscribers), "", t("no_stats")])

        avg_views = sum(posts_data) / len(posts_data)
        err = (avg_views / subscribers) * 100

        # --- Reactions ---
        if posts_with_reactions > 0:
            avg_reactions = total_reactions / posts_with_reactions
            reaction_rate = (avg_reactions / avg_views) * 100 if avg_views > 0 else 0
            if reaction_rate < 0.5:
                reaction_verdict = t("react_low")
            elif reaction_rate < 2:
                reaction_verdict = t("react_mid")
            else:
                reaction_verdict = t("react_ok")
        else:
            avg_reactions = 0
            reaction_rate = 0
            reaction_verdict = t("no_reactions")

        # --- Night activity ---
        night_share, night_verdict = analyze_night_activity(views_by_hour)

        # --- ERR verdict ---
        err_verdict = get_err_verdict(err, subscribers)

        # --- Build report ---
        report = (
            t("audit", channel_username.replace('@', '')) + "\n"
            + t("subs", subscribers) + "\n"
            + t("avg_views", posts_with_views, int(avg_views)) + "\n"
            + f"📈 ERR: {err:.2f}%\n\n"
            + f"{t(err_verdict)}\n\n"
        )

        if night_share is not None:
            report += t("night", night_share) + f"\n{night_verdict}\n\n"

        if posts_with_reactions > 0:
            report += t("reactions", int(avg_reactions), reaction_rate) + f"\n{reaction_verdict}\n\n"
        else:
            report += t("no_reactions") + "\n\n"

        # --- Overall verdict ---
        red_flags = 0

        if err_verdict in ("err_high", "err_critical"):
            red_flags += 2
        elif err_verdict == "err_medium":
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
            final_verdict = t("final_bad")
        elif red_flags >= 2:
            final_verdict = t("final_warn")
        else:
            final_verdict = t("final_ok")

        report += t("total", final_verdict)

        return report

    except Exception as e:
        return t("error", str(e)[:150])


# --- YouTube channel analysis ---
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
            return t("yt_not_found")

        url = f"https://www.googleapis.com/youtube/v3/channels?part=snippet,statistics&id={channel_id}&key={YOUTUBE_API_KEY}"
        async with aiohttp.ClientSession() as session:
            async with session.get(url) as resp:
                data = await resp.json()
                if not data.get('items'):
                    return t("yt_not_found")
                item = data['items'][0]
                title = item['snippet']['title']
                subs = int(item['statistics'].get('subscriberCount', 0))
                views = int(item['statistics'].get('viewCount', 0))
                videos = int(item['statistics'].get('videoCount', 0))

                # Average views per video
                avg_views_per_video = views / videos if videos > 0 else 0

                # Channel age
                published_at = item['snippet']['publishedAt']
                pub_date = datetime.fromisoformat(published_at.replace('Z', '+00:00'))
                now = datetime.now(timezone.utc)
                age_days = (now - pub_date).days
                age_years = age_days / 365.25

                # Channel health
                if videos > 0 and avg_views_per_video < 100 and subs > 10000:
                    health = t("yt_low")
                elif videos > 0 and avg_views_per_video > subs * 0.5:
                    health = t("yt_high")
                else:
                    health = t("yt_ok")

        report = t("yt_report", title, subs, views, videos,
                   int(avg_views_per_video), age_years, age_days)
        return f"{report}\n\n{health}"

    except Exception as e:
        return t("error", type(e).__name__)


# --- Instagram analysis ---
async def audit_instagram(username: str) -> str:
    return t("insta", username)


# --- Link router ---
async def analyze_link(text: str) -> str:
    text_lower = text.lower()

    if 'youtube.com' in text_lower or 'youtu.be' in text_lower or text.startswith('UC'):
        return await audit_youtube(text)

    if 'instagram.com' in text_lower:
        username = text.split('instagram.com/')[-1].split('/')[0].replace('@', '')
        return await audit_instagram(username)

    # Private link check
    if 't.me/+' in text_lower or 't.me/joinchat/' in text_lower:
        return t("private")

    if text.startswith('@') or 't.me/' in text_lower:
        if 't.me/' in text_lower:
            username = text.split('t.me/')[-1].split('/')[0].replace('@', '')
        else:
            username = text.replace('@', '')
        return await audit_telegram(username)

    return t("unknown")


# --- Handlers ---
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    set_lang(message.from_user.language_code if message.from_user else None)
    await message.answer(t("start"))


@dp.message()
async def handle_link(message: types.Message):
    set_lang(message.from_user.language_code if message.from_user else None)
    text = (message.text or "").strip()
    await message.answer(t("wait"))
    try:
        report = await analyze_link(text)
        await message.answer(report)
    except Exception as e:
        await message.answer(t("error", str(e)[:100]))


# --- Startup ---
async def main():
    print("Starting bot...")
    await tg_client.connect()

    if not await tg_client.is_user_authorized():
        print("Login required...")
        qr_login = await tg_client.qr_login()
        print(f"QR login link: {qr_login.url}")
        try:
            await qr_login.wait(timeout=120)
        except asyncio.TimeoutError:
            print("Login timed out.")
            return
        print("Login successful!")

    print("Telethon authorised.")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())