import os
import requests
import jdatetime
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
CHANNEL = "@GheymatTalaDollar24"

API_URL = "https://nerkhara.com/api/v1/latest.json"

PRICES = [
    ("usd", "دلار آزاد"),
    ("eur", "یورو"),
    ("gbp", "پوند انگلیس"),
    ("try", "لیر ترکیه"),
    ("aed", "درهم امارات"),
    ("cny", "یوان چین"),
    ("iqd", "دینار عراق"),
    ("afn", "افغانی"),
    ("gold-18k", "طلای ۱۸ عیار"),
    ("gold-24k", "طلای ۲۴ عیار"),
    ("coin-emami", "سکه امامی"),
    ("coin-bahar-azadi", "سکه بهار آزادی"),
    ("coin-half", "نیم سکه"),
    ("coin-quarter", "ربع سکه"),
    ("silver-999", "نقره ۹۹۹"),
    ("xau", "اونس جهانی طلا"),
    ("xag", "اونس جهانی نقره"),
]

def get_time(value):
    dt = datetime.fromisoformat(value).replace(tzinfo=timezone.utc)
    return dt.astimezone(ZoneInfo("Asia/Tehran")).strftime("%H:%M")

def main():
    response = requests.get(API_URL, timeout=20)
    response.raise_for_status()
    data = response.json()

    items = {
        item["id"]: item
        for item in data.get("items", [])
    }

    now = jdatetime.datetime.now().strftime("%Y/%m/%d - %H:%M")

    lines = [
        "📊 <b>آخرین قیمت ارز، طلا و سکه</b>",
        f"📅 {now}",
        "━━━━━━━━━━━━━━",
        "💱 <b>قیمت ارز</b>",
    ]

    for item_id, title in PRICES:
        item = items.get(item_id)

        if not item or item.get("stale") or item.get("price") is None:
            continue

        price = item["price"]
        unit = item.get("unit", "")

        if unit == "IRT":
            unit_text = "تومان"
        elif unit == "USD":
            unit_text = "دلار"
        else:
            unit_text = unit

        updated = item.get("updated_utc")
        time_text = get_time(updated) if updated else ""

        lines.append(
            f"▪️ {title}: <b>{price:,.0f}</b> {unit_text} "
            f"<i>({time_text})</i>"
        )

    lines.extend([
        "━━━━━━━━━━━━━━",
        "منبع قیمت‌ها: <a href='https://nerkhara.com'>نرخ‌آرا</a>",
        "⏱️ به‌روزرسانی خودکار",
    ])

    message = "\n".join(lines)

    telegram_url = f"https://api.telegram.org/bot{TOKEN}/sendMessage"

    result = requests.post(
        telegram_url,
        data={
            "chat_id": CHANNEL,
            "text": message,
            "parse_mode": "HTML",
            "disable_web_page_preview": True,
        },
        timeout=20,
    )

    result.raise_for_status()

if __name__ == "__main__":
    main()
