
import urllib.request
import re

URL = "https://shopee.vn/-Solo-pack-B%E1%BB%99-S%C6%B0u-T%E1%BA%ADp-%E1%BA%A2nh-Anh-T%C3%A0i-K26-%E2%80%93-Phi%C3%AAn-B%E1%BA%A3n-Gi%E1%BB%9Bi-H%E1%BA%A1n-V2-Official-Card-Funfusion-i.1713414188.55573139564"

req = urllib.request.Request(
    URL,
    headers={"User-Agent": "Mozilla/5.0"}
)

with urllib.request.urlopen(req, timeout=30) as r:
    html = r.read().decode("utf-8", errors="replace")

patterns = [
    "55573139564",
    "1713414188",
    "Funfusion",
    "Anh Tài",
    "itemid",
    "shopid",
    "og:title",
    "__NEXT_DATA__",
    "application/ld+json",
    "price_min",
    "stock"
]

for word in patterns:
    print(
        word,
        "=>",
        len(re.findall(re.escape(word), html, re.I))
    )

print("\nCác thẻ meta:")
for tag in re.findall(r'<meta[^>]+>', html, re.I):
    if any(x in tag.lower() for x in ["title", "description", "product"]):
        print(tag[:500])
