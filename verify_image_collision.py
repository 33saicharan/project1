import os
import sys
import django

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'grocery_aggregator.settings')
django.setup()

from aggregator.services.products_api import ProductsAPIService
from django.core.cache import cache

def verify_images():
    # Clear cache to ensure we get fresh results with the new priority logic
    print("Clearing cache...")
    cache.clear()
    
    test_cases = [
        ["India Gate Basmati Rice", "Fortune Basmati Rice", "Kohinoor Basmati Rice"],
        ["Amul Gold Milk", "Mother Dairy Milk", "Nandini Milk"],
        ["Aashirvaad Shudh Chakki Atta", "Patanjali Whole Wheat Atta", "Tata Sampann Atta"]
    ]
    
    for case in test_cases:
        print(f"Testing group: {case}")
        images = {}
        for name in case:
            img = ProductsAPIService.get_product_image(name)
            images[name] = img
            # print(f"  - {name}: {img}")
        
        unique_images = set(images.values())
        if len(unique_images) == 1:
            print("  !!! ALL PRODUCTS IN THIS GROUP HAVE THE SAME IMAGE !!!")
            print(f"  Shared Image: {list(unique_images)[0][:60]}...")
        else:
            print(f"  Group has {len(unique_images)} unique images.")
            for name, img in images.items():
                print(f"    {name}: {img[:60]}...")
        print("-" * 20)

if __name__ == "__main__":
    verify_images()
