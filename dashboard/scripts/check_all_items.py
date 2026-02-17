import requests
import os
import time

# Path to ingredients file
INGREDIENTS_FILE = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), "ingredients.txt")

def load_ingredients():
    if not os.path.exists(INGREDIENTS_FILE):
        print(f"Error: {INGREDIENTS_FILE} not found.")
        return []
    
    # Use utf-8-sig to automatically handle BOM if present
    with open(INGREDIENTS_FILE, "r", encoding="utf-8-sig") as f:
        # Filter out empty lines and comments if any
        items = [line.strip() for line in f.readlines() if line.strip() and not line.startswith("#")]
    return items

def check_images():
    items = load_ingredients()
    
    if not items:
        # Fallback to a small list if file is empty
        items = ["Pomegranate", "Papaya", "Basmati Rice", "Paneer"]

    print("=" * 80)
    print(f"MEALDB IMAGE AVAILABILITY CHECK ({len(items)} items)")
    print("=" * 80)

    session = requests.Session()
    adapter = requests.adapters.HTTPAdapter(max_retries=3)
    session.mount("https://", adapter)

    for item in items[:50]: # Limit to first 50 for performance in this check
        url = f"https://www.themealdb.com/images/ingredients/{item.replace(' ', '%20')}.png"
        try:
            # Using a session and smaller timeout to handle flaky connections
            r = session.head(url, timeout=3, allow_redirects=True)
            status = "FOUND" if r.status_code == 200 else "NOT FOUND"
            # Use .encode().decode() to safely print characters that terminal might not support
            safe_item = item.encode('ascii', errors='replace').decode('ascii')
            print(f"  {safe_item:<30} | {status:<15} | {r.status_code}")
        except requests.exceptions.RequestException as e:
            safe_item = item.encode('ascii', errors='replace').decode('ascii')
            print(f"  {safe_item:<30} | CONNECTION ERROR | {str(e)[:30]}")
        
        # Micro-sleep to avoid triggering rate limits
        time.sleep(0.1)

    print("\n" + "=" * 80)
    if len(items) > 50:
        print(f"Checked first 50 items out of {len(items)} found in ingredients.txt.")

if __name__ == "__main__":
    check_images()
