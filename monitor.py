
import os
import json
import urllib.request
import urllib.parse
from pathlib import Path
from datetime import datetime, timezone

SHOP_ID = "1713414188"
ITEM_ID = "55573139564"

BOT_TOKEN = os.environ["BOT_TOKEN"]
CHAT_ID = os.environ["CHAT_ID"]

STATE_FILE = Path("state/stock.json")

PRODUCT_URL = (
    "https://shopee.vn/-Solo-pack-B%E1%BB%99-S%C6%B0u-T%E1%BA%ADp-"
    "%E1%BA%A2nh-Anh-T%C3%A0i-K26-i.1713414188.55573139564"
)

API_URL = (
    "https://shopee.vn/api/v4/item/get"
    f"?itemid={ITEM_ID}&shopid={SHOP_ID}"
)


def get_stock():
    request = urllib.request.Request(
        API_URL,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Referer": PRODUCT_URL,
            "Accept": "application/json"
        }
    )

    with urllib.request.urlopen(request, timeout=20) as response:
        data = json.loads(response.read().decode("utf-8"))

    item = data.get("data")

    if not item:
        raise RuntimeError("Shopee không trả về dữ liệu sản phẩm")

    models = item.get("models")

    if isinstance(models, list) and models:
        if not all("stock" in model for model in models):
            raise RuntimeError("Không đọc được tồn kho các phân loại")

        return sum(max(0, int(model["stock"])) for model in models)

    if "stock" in item:
        return max(0, int(item["stock"]))

    raise RuntimeError("Không tìm thấy dữ liệu tồn kho")


def send_telegram(message):
    url = f"https://api.telegram.org/bot{BOT_TOKEN}/sendMessage"

    body = urllib.parse.urlencode({
        "chat_id": CHAT_ID,
        "text": message
    }).encode()

    request = urllib.request.Request(url, data=body)

    with urllib.request.urlopen(request, timeout=20) as response:
        result = json.loads(response.read().decode())

    if not result.get("ok"):
        raise RuntimeError("Telegram gửi thông báo thất bại")


def load_state():
    if STATE_FILE.exists():
        return json.loads(STATE_FILE.read_text())

    return None


def save_state(available):
    STATE_FILE.parent.mkdir(parents=True, exist_ok=True)

    STATE_FILE.write_text(json.dumps({
        "available": available
    }))


def main():
    stock = get_stock()
    available = stock > 0

    previous = load_state()

    print("Thời gian:", datetime.now(timezone.utc).isoformat())
    print("Tồn kho:", stock)

    if available and (previous is None or not previous["available"]):
        message = (
            "🚨 FUNFUSION PACK ĐÃ MỞ BÁN!\n\n"
            "Solo Pack K26 V2\n"
            f"Tồn kho phát hiện: {stock}\n\n"
            f"👉 Mua ngay: {PRODUCT_URL}"
        )

        send_telegram(message)
        print("Đã gửi cảnh báo Telegram!")

    elif not available:
        print("Sản phẩm hiện hết hàng.")

    else:
        print("Sản phẩm vẫn đang mở bán.")

    save_state(available)


if __name__ == "__main__":
    main()
