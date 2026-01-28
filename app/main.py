import os
import sys
import time

from app.config import settings
from app.db import init_db
from app.repository import upsert_car
from app.scraper.listing import fetch_listing_page, parse_listing, make_page_url
from app.scraper.details import fetch_detail_page, parse_car_details


def main():
    os.environ["PYTHONUNBUFFERED"] = "1"
    sys.stdout.reconfigure(line_buffering=True)

    print("🚀 App started", flush=True)
    print(f"🔗 START URL: {settings.start_url}", flush=True)

    print("⏳ Waiting for DB...", flush=True)
    time.sleep(2)
    init_db()
    print("✅ DB initialized.", flush=True)

    pages = getattr(settings, "pages", 3)
    limit = getattr(settings, "limit", 20)
    delay = getattr(settings, "delay", 0.3)

    # 1) listing
    all_links = []
    for p in range(1, pages + 1):
        page_url = make_page_url(settings.start_url, p)
        listing_html, final_url = fetch_listing_page(page_url)
        links = parse_listing(listing_html)
        print(f"📄 Page {p}: {final_url} | links={len(links)}", flush=True)
        all_links.extend(links)
        time.sleep(delay)

    # uniq keep order
    seen = set()
    uniq_links = []
    for u in all_links:
        if u not in seen:
            seen.add(u)
            uniq_links.append(u)

    print(f"🔎 Total unique links: {len(uniq_links)}", flush=True)

    # 2) details + upsert/update
    processed = 0
    saved = 0
    updated = 0
    existed = 0

    for i, car_url in enumerate(uniq_links[:limit], start=1):
        try:
            html = fetch_detail_page(car_url)
            data = parse_car_details(html, car_url)

            status, changed = upsert_car(data)

            if status == "saved":
                saved += 1
                icon = "✅ saved"
            elif status == "updated":
                updated += 1
                icon = "🛠️ updated"
            else:
                existed += 1
                icon = "⏭️ exists"

            print(f"[{i}] {icon}: {car_url} | price={data['price_usd']}", flush=True)

            processed += 1
            time.sleep(delay)

        except Exception as e:
            print(f"[{i}] ❌ error for {car_url}: {e}", flush=True)

    print(
        f"✅ Done. Processed: {processed}, saved: {saved}, updated: {updated}, exists: {existed}",
        flush=True
    )


if __name__ == "__main__":
    main()