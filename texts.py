"""Bot texts in German, English and Russian."""
from contextvars import ContextVar

lang: ContextVar[str] = ContextVar("lang", default="en")
LANGS = ("de", "en", "ru")

TEXTS = {
 "no_data": ("keine Daten", "no data", "нет данных"),
 "no_views": ("keine Aufrufe", "no views", "нет просмотров"),
 "night_high": ("⚠️ hohe Nachtaktivität, Manipulation möglich", "⚠️ high night activity, possible manipulation", "⚠️ высокая ночная активность — возможна накрутка"),
 "night_mid": ("🟡 mäßige Nachtaktivität", "🟡 moderate night activity", "🟡 умеренная ночная активность"),
 "night_ok": ("✅ normale Nachtaktivität", "✅ normal night activity", "✅ нормальная ночная активность"),
 "err_critical": ("⚠️ KRITISCHES RISIKO: sehr geringes Engagement.", "⚠️ CRITICAL RISK: very low engagement.", "⚠️ КРИТИЧЕСКИЙ РИСК: очень низкая вовлечённость."),
 "err_medium": ("🟡 MITTLERES RISIKO: Engagement unter dem Normalwert.", "🟡 MEDIUM RISK: engagement below normal.", "🟡 СРЕДНИЙ РИСК: вовлечённость ниже нормы."),
 "err_high": ("⚠️ AUFFÄLLIG HOHE ERR: Manipulation möglich.", "⚠️ UNUSUALLY HIGH ERR: possible manipulation.", "⚠️ АНОМАЛЬНО ВЫСОКИЙ ERR: возможна накрутка."),
 "err_ok": ("✅ GUTER WERT: Engagement ist normal.", "✅ GOOD: engagement is normal.", "✅ ХОРОШИЙ ПОКАЗАТЕЛЬ: вовлечённость в норме."),
 "no_subs": ("❌ Abonnentenzahl nicht verfügbar.", "❌ Could not get the subscriber count.", "❌ Не удалось получить количество подписчиков."),
 "channel": ("📊 Kanal: @{}", "📊 Channel: @{}", "📊 Канал: @{}"),
 "subs": ("👥 Abonnenten: {:,}", "👥 Subscribers: {:,}", "👥 Подписчиков: {:,}"),
 "no_stats": ("❌ Zu wenig Daten: Die Beitragsstatistik ist nicht sichtbar.", "❌ Not enough data: post statistics are hidden.", "❌ Недостаточно данных: у постов закрыта статистика."),
 "react_low": ("⚠️ sehr wenige Reaktionen, passives Publikum", "⚠️ very few reactions, passive audience", "⚠️ очень мало реакций — аудитория пассивна"),
 "react_mid": ("🟡 durchschnittliche Reaktionen", "🟡 average level of reactions", "🟡 средний уровень реакций"),
 "react_ok": ("✅ gute Reaktion des Publikums", "✅ good audience response", "✅ хорошая реакция аудитории"),
 "audit": ("📊 Kanalprüfung: @{}", "📊 Channel audit: @{}", "📊 Аудит канала: @{}"),
 "avg_views": ("👁 Durchschnittliche Aufrufe ({} Beiträge): {:,}", "👁 Average views ({} posts): {:,}", "👁 Средний охват ({} постов): {:,}"),
 "night": ("🌙 Nachtaktivität: {:.1f}%", "🌙 Night activity: {:.1f}%", "🌙 Ночная активность: {:.1f}%"),
 "reactions": ("❤️ Reaktionen im Schnitt: {} ({:.2f}% der Aufrufe)", "❤️ Average reactions: {} ({:.2f}% of views)", "❤️ Средние реакции: {} ({:.2f}% от охвата)"),
 "no_reactions": ("❤️ Reaktionen: deaktiviert oder keine", "❤️ Reactions: disabled or none", "❤️ Реакции: не открыты или отсутствуют"),
 "final_bad": ("🚨 NICHT EMPFOHLEN: Kanal ist wahrscheinlich manipuliert.", "🚨 NOT RECOMMENDED: the channel is likely manipulated.", "🚨 НЕ РЕКОМЕНДУЮ: канал с высокой вероятностью накручен."),
 "final_warn": ("⚠️ VORSICHT: Anzeichen für Manipulation. Manuell prüfen.", "⚠️ CAUTION: signs of manipulation. Check manually.", "⚠️ ОСТОРОЖНО: есть признаки накрутки. Требуется ручная проверка."),
 "final_ok": ("✅ Der Kanal wirkt echt.", "✅ The channel looks genuine.", "✅ Канал выглядит живым."),
 "total": ("📋 FAZIT: {}", "📋 RESULT: {}", "📋 ИТОГ: {}"),
 "error": ("❌ Fehler: {}", "❌ Error: {}", "❌ Ошибка: {}"),
 "yt_not_found": ("❌ YouTube-Kanal nicht gefunden. Bitte ID (UC...), Link oder @handle senden.", "❌ YouTube channel not found. Send an ID (UC...), link or @handle.", "❌ Не удалось найти YouTube-канал. Укажите ID (UC...), ссылку или @handle."),
 "yt_low": ("🟡 Auffällig: viele Abonnenten, aber wenige Aufrufe pro Video.", "🟡 Suspicious: many subscribers but few views per video.", "🟡 Подозрительно: много подписчиков, но мало просмотров на видео."),
 "yt_high": ("✅ Hohes Engagement: Aufrufe pro Video passen zur Abonnentenzahl.", "✅ High engagement: views per video match the subscriber count.", "✅ Высокая вовлечённость: просмотры на видео сопоставимы с числом подписчиков."),
 "yt_ok": ("✅ Werte im normalen Bereich.", "✅ Metrics are within the normal range.", "✅ Показатели в пределах нормы."),
 "yt_report": ("📺 YouTube-Kanal: {}\n👥 Abonnenten: {:,}\n👁 Aufrufe gesamt: {:,}\n🎬 Videos: {:,}\n📊 Aufrufe pro Video: {:,}\n📅 Kanalalter: {:.1f} Jahre ({:,} Tage)", "📺 YouTube channel: {}\n👥 Subscribers: {:,}\n👁 Total views: {:,}\n🎬 Videos: {:,}\n📊 Average views per video: {:,}\n📅 Channel age: {:.1f} years ({:,} days)", "📺 YouTube-канал: {}\n👥 Подписчиков: {:,}\n👁 Всего просмотров: {:,}\n🎬 Видео: {:,}\n📊 Средние просмотры на видео: {:,}\n📅 Возраст канала: {:.1f} лет ({:,} дней)"),
 "insta": ("📸 Instagram: @{}\n\n⚠️ Die Instagram-Analyse ist noch nicht verfügbar.", "📸 Instagram: @{}\n\n⚠️ Instagram analysis is not available yet.", "📸 Instagram: @{}\n\n⚠️ Анализ Instagram временно недоступен."),
 "private": ("❌ Private Kanäle werden nicht unterstützt. Bitte einen öffentlichen Link (t.me/username) senden.", "❌ Private channels are not supported. Send a public link (t.me/username).", "❌ Приватные каналы не поддерживаются. Найдите публичную ссылку вида t.me/username."),
 "unknown": ("❌ Link nicht erkannt. Unterstützt: Telegram, YouTube, Instagram.", "❌ Link not recognised. Supported: Telegram, YouTube, Instagram.", "❌ Не удалось распознать ссылку. Поддерживаются: Telegram, YouTube, Instagram."),
 "start": ("👋 Hallo! Ich bin der Audit Bot.\n\nSende mir einen Link:\n• Telegram-Kanal (@username oder t.me/...)\n• YouTube-Kanal (youtube.com/@... oder UC-ID)\n• Instagram (noch nicht verfügbar)", "👋 Hi! I am Audit Bot.\n\nSend me a link:\n• Telegram channel (@username or t.me/...)\n• YouTube channel (youtube.com/@... or UC ID)\n• Instagram (not available yet)", "👋 Привет! Я Audit Bot.\n\nОтправь ссылку:\n• Telegram-канал (@username или t.me/...)\n• YouTube-канал (youtube.com/@... или ID UC...)\n• Instagram (пока недоступен)"),
 "wait": ("⏳ Analysiere...", "⏳ Analysing...", "⏳ Анализирую..."),
}


def set_lang(code: str | None) -> None:
    short = (code or "")[:2]
    lang.set(short if short in LANGS else "en")


def t(key: str, *args) -> str:
    return TEXTS[key][LANGS.index(lang.get())].format(*args)
