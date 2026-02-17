import os
import django
import sys

# Set up Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'grocery_aggregator.settings')
django.setup()

from aggregator.services.products_api import ProductsAPIService

test_items = [
    "Capsicum",
    "Cauliflower",
    "Sweet Potato",
    "Spinach"
]

print(f"{'Product':<20} | {'Image URL'}")
print("-" * 60)

for item in test_items:
    url = ProductsAPIService.fetch_image(item)
    print(f"{item:<20} | {url}")
