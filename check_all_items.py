import requests

# Items to check from user request
items_to_check = {
    "Fruits": ["Pomegranate", "Papaya", "Plum", "Peach", "Dragon Fruit", "Blueberry", "Raspberry", "Avocado", "Blueberries", "Raspberries"],
    "Dairy": ["Paneer", "Butter", "Cheese", "Yogurt", "Yoghurt", "Cheddar Cheese", "Mozzarella"],
    "Rice": ["Basmati Rice", "Brown Rice", "Jasmine Rice", "Red Rice", "Rice"],
    "Pulses": ["Chickpeas", "Black Beans", "Lentils", "Red Lentils"]
}

print("="* 80)
print("MEALDB IMAGE AVAILABILITY CHECK")
print("="* 80)

for category, items in items_to_check.items():
    print(f"\n{category}:")
    print("-"* 60)
    for item in items:
        url = f"https://www.themealdb.com/images/ingredients/{item.replace(' ', '%20')}.png"
        try:
            r = requests.head(url, timeout=5, allow_redirects=True)
            status = "FOUND" if r.status_code == 200 else "NOT FOUND"
            print(f"  {item:<20} | {status:<15} | {r.status_code}")
        except Exception as e:
            print(f"  {item:<20} | ERROR       | {str(e)[:30]}")

print("\n" + "="* 80)
