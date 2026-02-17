import requests

test_urls = [
    "https://www.themealdb.com/images/ingredients/cauliflower.png",
    "https://www.themealdb.com/images/ingredients/Cauliflower.png",
    "https://www.themealdb.com/images/ingredients/capsicum.png",
    "https://www.themealdb.com/images/ingredients/sweet_potato.png",
    "https://www.themealdb.com/images/ingredients/Sweet_Potato.png",
    "https://www.themealdb.com/images/ingredients/Sweet%20Potato.png",
    "https://www.themealdb.com/images/ingredients/cauliflower-small.png",
]

print(f"{'URL':<65} | {'Status'}")
print("-" * 75)

for url in test_urls:
    try:
        r = requests.head(url, timeout=5, allow_redirects=True)
        print(f"{url:<65} | {r.status_code}")
    except Exception as e:
        print(f"{url:<65} | Error: {e}")
