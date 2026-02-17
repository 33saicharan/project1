import os
import sys
import django
from decimal import Decimal

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'grocery_aggregator.settings')
django.setup()

from aggregator.services.products_api import ProductsAPIService

def check_duplicates(category_name):
    print(f"Checking category: {category_name}")
    products = ProductsAPIService.get_products_by_category(category_name)
    names = [p['name'] for p in products]
    unique_names = set(names)
    
    print(f"Total: {len(products)}, Unique: {len(unique_names)}")
    if len(products) != len(unique_names):
        print("DUPLICATES FOUND:")
        seen = set()
        for name in names:
            if name in seen:
                print(f"  - {name}")
            seen.add(name)
    else:
        print("No duplicates found by name.")

if __name__ == "__main__":
    categories = ["Vegetables", "Fruits", "Dairy", "Staples", "Rice", "Atta & Flour", "Dal & Pulses", "Eggs", "Snacks & Munchies"]
    for cat in categories:
        check_duplicates(cat)
        print("-" * 20)
