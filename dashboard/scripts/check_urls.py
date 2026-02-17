import requests

urls = {
    "Capsicum": "https://www.themealdb.com/images/ingredients/Capsicum.png",
    "Cauliflower": "https://www.themealdb.com/images/ingredients/Cauliflower.png",
    "Sweet Potato": "https://www.themealdb.com/images/ingredients/Sweet%20Potato.png",
    "Spinach": "https://www.themealdb.com/images/ingredients/Spinach.png",
    "Potatoes": "https://www.themealdb.com/images/ingredients/Potatoes.png",
    "Potato": "https://www.themealdb.com/images/ingredients/Potato.png",
    "Bell Pepper": "https://www.themealdb.com/images/ingredients/Bell%20Pepper.png",
}

print(f"{'URL':<60} | {'Status'}")
print("-" * 70)

for name, url in urls.items():
    try:
        r = requests.head(url, timeout=5, allow_redirects=True)
        print(f"{url:<60} | {r.status_code}")
    except Exception as e:
        print(f"{url:<60} | Error: {e}")
