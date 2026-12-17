[Deutsch](#deutsch) | [English](#english)

## Deutsch

### Audit Bot: Analyse von Telegram- und YouTube-Kanälen

Telegram-Bot in Python, der öffentliche Kanäle prüft und Hinweise auf künstliche Reichweite gibt. Entwickelt mit KI-Unterstützung. Der Bot antwortet auf Deutsch, Englisch oder Russisch, je nach Spracheinstellung in Telegram.

### Funktionen
- **Telegram:** Abonnenten, durchschnittliche Aufrufe der letzten 30 Beiträge, ERR, Reaktionsrate, Gesamtbewertung
- **YouTube:** Abonnenten, Aufrufe, Videos, Durchschnitt pro Video, Kanalalter
- **Instagram:** noch nicht umgesetzt (Platzhalter)

### Technik
Python, asyncio, aiogram 3, Telethon, aiohttp, YouTube Data API v3

### Installation
1. `pip install -r requirements.txt`
2. `.env.example` nach `.env` kopieren und eigene Werte eintragen
3. `python bot.py` (beim ersten Start Anmeldung in Telegram per QR-Link)

### Grenzen
- Die Bewertung beruht auf einfachen Schwellenwerten und ist kein Beweis für Manipulation.
- Der Wert „Nachtaktivität“ richtet sich nach der Veröffentlichungszeit der Beiträge (UTC), nicht nach dem Zeitpunkt der Aufrufe.

## English

### Audit Bot: Telegram and YouTube channel analysis

A Telegram bot written in Python that checks public channels for signs of artificial reach. Built with AI assistance. The bot replies in German, English or Russian, based on your Telegram language.

### Features
- **Telegram:** subscribers, average views of the last 30 posts, ERR, reaction rate, overall rating
- **YouTube:** subscribers, views, videos, average views per video, channel age
- **Instagram:** not implemented yet (placeholder)

### Tech stack
Python, asyncio, aiogram 3, Telethon, aiohttp, YouTube Data API v3

### Installation
1. `pip install -r requirements.txt`
2. Copy `.env.example` to `.env` and fill in your own values
3. `python bot.py` (on first start, log in to Telegram via the QR link)

### Limitations
- The rating is based on simple thresholds and is not proof of manipulation.
- "Night activity" is based on when posts were published (UTC), not on when they were viewed.
