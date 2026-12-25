
import os
import json
import re
import urllib.request
import urllib.error
from pathlib import Path
from datetime import datetime, timezone

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

URL = "https://shopee.vn/-Solo-pack-B%E1%BB%99-S%C6%B0u-T%E1%BA%ADp-%E1%BA%A2nh-Anh-T%C3%A0i-K26-%E2%80%93-Phi%C3%AAn-B%E1%BA%A3n-Gi%E1%BB%9Bi-H%E1%BA%A1n-V2-Official-Card-Funfusion-i.1713414188.55573139564"

STATE = Path("state/stock.json")


def send_telegram(message):
    import urllib.parse

    data = urllib.parse.urlencode({
        "chat_id": CHAT_ID,
        "text": message
    }).encode()

    req = urllib.request.Request(
        f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage",
        data=data
    )

    with urllib.request.urlopen(req, timeout=20) as r:
        result = json.loads(r.read())

    if not result.get("ok"):
        raise RuntimeError("Telegram notification failed")


def check_page():
    req = urllib.request.Request(
        URL,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; StockMonitor/1.0)",
            "Accept": "text/html,application/xhtml+xml",
            "Accept-Language": "vi-VN,vi;q=0.9"
        }
    )

    with urllib.request.urlopen(req, timeout=30) as response:
        html = response.read().decode("utf-8", errors="replace")

    if len(html) < 1000:
        raise RuntimeError("Trang trả về không đủ dữ liệu")

    # Không kết luận hết hàng nếu trang thiếu thông tin.
    text = re.sub(r"<[^>]+>", " ", html)
    text = re.sub(r"\s+", " ", text).lower()

    sold_words = ["đã bán hết", "hết hàng", "sold out"]
    buy_words = ["mua ngay", "thêm vào giỏ hàng"]

    sold = any(word in text for word in sold_words)
    buy = any(word in text for word in buy_words)

    if sold and not buy:
        return False

    if buy and not sold:
        return True

    raise RuntimeError(
        "Không xác định được trạng thái sản phẩm từ HTML"
    )


def main():
    available = check_page()

    previous = None

    if STATE.exists():
        previous = json.loads(STATE.read_text())["available"]

    if available and previous is False:
        send_telegram(
            "🚨 FUNFUSION PACK CÓ THỂ ĐÃ MỞ BÁN!\n\n"
            "Solo Pack K26 V2\n"
            "Hãy kiểm tra ngay trên Shopee:\n"
            + URL
        )

    elif previous is None:
        print("Đã ghi nhận trạng thái ban đầu:", available)

    else:
        print("Trạng thái không thay đổi:", available)

    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps({"available": available}))

    print("Thời gian:", datetime.now(timezone.utc).isoformat())


if __name__ == "__main__":
    main()
