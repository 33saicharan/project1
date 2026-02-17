import requests

test_urls = {
    "Sweet Potatoes": "https://www.themealdb.com/images/ingredients/Sweet%20Potatoes.png",
    "Sweet Potato (Singular)": "https://www.themealdb.com/images/ingredients/Sweet%20Potato.png",
    "Green Pepper": "https://www.themealdb.com/images/ingredients/Green%20Pepper.png",
    "Red Pepper": "https://www.themealdb.com/images/ingredients/Red%20Pepper.png",
    "Cauliflower": "https://www.themealdb.com/images/ingredients/Cauliflower.png",
    "cauliflower": "https://www.themealdb.com/images/ingredients/cauliflower.png",
}

for name, url in test_urls.items():
    r = requests.head(url, timeout=5, allow_redirects=True)
    print(f"{name:<25} | {r.status_code}")
