
import urllib.request
import re

URL = "https://shopee.vn/-Solo-pack-B%E1%BB%99-S%C6%B0u-T%E1%BA%ADp-%E1%BA%A2nh-Anh-T%C3%A0i-K26-%E2%80%93-Phi%C3%AAn-B%E1%BA%A3n-Gi%E1%BB%9Bi-H%E1%BA%A1n-V2-Official-Card-Funfusion-i.1713414188.55573139564"

req = urllib.request.Request(
    URL,
    headers={
        "User-Agent": "Mozilla/5.0",
        "Accept-Language": "vi-VN,vi;q=0.9"
    }
)

with urllib.request.urlopen(req, timeout=30) as response:
    html = response.read().decode("utf-8", errors="replace")

print("HTML length:", len(html))
print("Title:", re.findall(r"<title[^>]*>(.*?)</title>", html, re.I | re.S)[:1])

for word in ["stock", "sold out", "hết hàng", "mua ngay", "price"]:
    print(word, ":", word.lower() in html.lower())

print("HTML preview:")
print(html[:1500])
