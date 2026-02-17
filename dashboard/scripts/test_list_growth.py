import os
import sys
import django

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'grocery_aggregator.settings')
django.setup()

from aggregator.services.products_api import ProductsAPIService

def test_list_growth():
    cat = "Fruits"
    print(f"Testing list growth for category: {cat}")
    
    initial_len = len(ProductsAPIService.get_products_by_category(cat))
    print(f"Initial length: {initial_len}")
    
    for i in range(5):
        current_len = len(ProductsAPIService.get_products_by_category(cat))
        print(f"Call {i+1} length: {current_len}")
        if current_len != initial_len:
            print(f"!!! SIZE CHANGED to {current_len} !!!")
            return
    
    print("List size remains stable.")

if __name__ == "__main__":
    test_list_growth()
