
import os
import requests
import jdatetime
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
from html import escape

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHANNEL = "@GheymatTalaDollar24"
API_URL = "https://nerkhara.com/api/v1/latest.json"

CURRENCIES = [
    ("usd", "🇺🇸 دلار آمریکا"),
    ("eur", "🇪🇺 یورو"),
    ("gbp", "🇬🇧 پوند انگلیس"),
    ("aed", "🇦🇪 درهم امارات"),
    ("try", "🇹🇷 لیر ترکیه"),
    ("cny", "🇨🇳 یوان چین"),
    ("iqd", "🇮🇶 دینار عراق"),
    ("afn", "🇦🇫 افغانی"),
    ("cad", "🇨🇦 دلار کانادا"),
    ("aud", "🇦🇺 دلار استرالیا"),
    ("nzd", "🇳🇿 دلار نیوزیلند"),
    ("chf", "🇨🇭 فرانک سوئیس"),
    ("jpy", "🇯🇵 ین ژاپن"),
    ("sar", "🇸🇦 ریال عربستان"),
    ("qar", "🇶🇦 ریال قطر"),
    ("kwd", "🇰🇼 دینار کویت"),
    ("omr", "🇴🇲 ریال عمان"),
    ("bhd", "🇧🇭 دینار بحرین"),
    ("rub", "🇷🇺 روبل روسیه"),
    ("inr", "🇮🇳 روپیه هند"),
    ("pkr", "🇵🇰 روپیه پاکستان"),
    ("sek", "🇸🇪 کرون سوئد"),
    ("nok", "🇳🇴 کرون نروژ"),
    ("dkk", "🇩🇰 کرون دانمارک"),
    ("lbp", "🇱🇧 لیره لبنان"),
    ("syp", "🇸🇾 لیره سوریه"),
    ("myr", "🇲🇾 رینگیت مالزی"),
    ("sgd", "🇸🇬 دلار سنگاپور"),
    ("hkd", "🇭🇰 دلار هنگ‌کنگ"),
    ("thb", "🇹🇭 بات تایلند"),
    ("idr", "🇮🇩 روپیه اندونزی"),
    ("krw", "🇰🇷 وون کره جنوبی"),
    ("azn", "🇦🇿 منات آذربایجان"),
    ("amd", "🇦🇲 درام ارمنستان"),
    ("gel", "🇬🇪 لاری گرجستان"),
    ("kgs", "🇰🇬 سوم قرقیزستان"),
    ("uzs", "🇺🇿 سوم ازبکستان"),
    ("tjs", "🇹🇯 سامانی تاجیکستان"),
    ("tmt", "🇹🇲 منات ترکمنستان"),
    ("kzt", "🇰🇿 تنگه قزاقستان"),
    ("brl", "🇧🇷 رئال برزیل"),
    ("mxn", "🇲🇽 پزوی مکزیک"),
    ("zar", "🇿🇦 راند آفریقای جنوبی"),
    ("uah", "🇺🇦 گریونا اوکراین"),
    ("usdt", "💵 تتر"),
]

GOLD = [
    ("gold-18k", "طلای ۱۸ عیار"),
    ("gold-24k", "طلای ۲۴ عیار"),
    ("gold-mesghal", "مثقال طلا"),
    ("coin-emami", "سکه امامی"),
    ("coin-bahar-azadi", "سکه بهار آزادی"),
    ("coin-half", "نیم سکه"),
    ("coin-quarter", "ربع سکه"),
    ("coin-gram", "سکه گرمی"),
    ("silver-999", "نقره ۹۹۹"),
]

WORLD = [
    ("xau", "🥇 اونس جهانی طلا"),
    ("xag", "🥈 اونس جهانی نقره"),
    ("xpt", "⚪ اونس جهانی پلاتین"),
    ("xpd", "⚪ اونس جهانی پالادیوم"),
]


def iran_time(value):
    dt = datetime.fromisoformat(value)
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    return dt.astimezone(
        ZoneInfo("Asia/Tehran")
    ).strftime("%H:%M")


def get_line(items, item_id, title):
    item = items.get(item_id)

    if not item:
        return None

    if item.get("stale") or item.get("price") is None:
        return None

    price = float(item["price"])
    unit = item.get("unit", "")

    if unit == "IRT":
        value = f"{price:,.0f} تومان"
    elif unit == "USD":
        value = f"{price:,.2f} دلار"
    elif unit == "USDT":
        value = f"{price:,.2f} تتر"
    else:
        return None

    updated = item.get("updated_utc")
    time_text = iran_time(updated) if updated else "نامشخص"

    return f"▪️ {title}: <b>{value}</b> <i>({time_text})</i>"


def add_section(lines, items, title, entries):
    section = []

    for item_id, name in entries:
        line = get_line(items, item_id, name)
        if line:
            section.append(line)

    if section:
        lines.append("")
        lines.append(title)
        lines.append("━━━━━━━━━━━━━━")
        lines.extend(section)


def main():
    response = requests.get(API_URL, timeout=30)
    response.raise_for_status()
    data = response.json()

    items = {
        item["id"]: item
        for item in data.get("items", [])
    }

    today = jdatetime.datetime.now().strftime(
        "%Y/%m/%d - %H:%M"
    )

    lines = [
        "📊 <b>نبض بازار</b>",
        "💹 <b>قیمت لحظه‌ای ارز و طلا</b>",
        f"📅 {today}",
    ]

    add_section(
        lines, items,
        "💱 بخش اول | ارزهای بازار",
        CURRENCIES
    )

    add_section(
        lines, items,
        "🪙 بخش دوم | طلا، سکه و نقره",
        GOLD
    )

    add_section(
        lines, items,
        "🌍 بخش سوم | اونس جهانی",
        WORLD
    )

    lines.extend([
        "",
        "━━━━━━━━━━━━━━",
        "🔄 به‌روزرسانی خودکار",
        "📡 منبع: <a href='https://nerkhara.com'>نرخ‌آرا</a>",
    ])

    message = "\n".join(lines)

    telegram_url = (
        f"https://api.telegram.org/bot{TOKEN}/sendMessage"
    )

    result = requests.post(
        telegram_url,
        data={
            "chat_id": CHANNEL,
            "text": message,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        },
        timeout=30,
    )

    result.raise_for_status()


if __name__ == "__main__":
    main()
    
