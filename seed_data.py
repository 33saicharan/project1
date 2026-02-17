import os
import django
import random
from decimal import Decimal

# Set up Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'grocery_aggregator.settings')
django.setup()

from category.models import Category
from products.models import Product
from aggregator.models import Platform, PlatformPrice
from django.utils.text import slugify

def populate():
    print("Populating database with demo data...")

    # 1. Create Categories
    categories_data = [
        {"name": "Vegetables", "icon": "fa-carrot", "slug": "vegetables"},
        {"name": "Fruits", "icon": "fa-apple-alt", "slug": "fruits"},
        {"name": "Dairy", "icon": "fa-cheese", "slug": "dairy"},
        {"name": "Eggs", "icon": "fa-egg", "slug": "eggs"},
        {"name": "Snacks & Munchies", "icon": "fa-cookie", "slug": "snacks-munchies"},
        {"name": "Atta & Flour", "icon": "fa-mortar-pestle", "slug": "atta-flour"},
        {"name": "Rice", "icon": "fa-seedling", "slug": "rice"},
        {"name": "Dal & Pulses", "icon": "fa-vial", "slug": "dal-pulses"},
    ]
    
    cat_map = {}
    for c in categories_data:
        cat, created = Category.objects.get_or_create(name=c['name'], defaults={'icon': c['icon'], 'slug': c['slug']})
        cat_map[c['name']] = cat

    # 2. Create Platforms
    platforms_data = ["Amazon", "Zepto", "Blinkit"]
    plats = []
    for p_name in platforms_data:
        plat, created = Platform.objects.get_or_create(name=p_name)
        plats.append(plat)

    # 3. Create Products
    products_data = [
        # Vegetables
        {"name": "Potato", "cat": "Vegetables", "base": 30, "unit": "1 kg", "img": "https://placehold.co/400x400/brown/white?text=Potato"},
        {"name": "Tomato", "cat": "Vegetables", "base": 40, "unit": "1 kg", "img": "https://placehold.co/400x400/red/white?text=Tomato"},
        {"name": "Onion", "cat": "Vegetables", "base": 35, "unit": "1 kg", "img": "https://placehold.co/400x400/purple/white?text=Onion"},
        {"name": "Carrot", "cat": "Vegetables", "base": 50, "unit": "1 kg", "img": "https://placehold.co/400x400/orange/white?text=Carrot"},
        {"name": "Cabbage", "cat": "Vegetables", "base": 25, "unit": "1 Unit", "img": "https://placehold.co/400x400/green/white?text=Cabbage"},
        {"name": "Capsicum", "cat": "Vegetables", "base": 60, "unit": "500g", "img": "https://placehold.co/400x400/green/white?text=Capsicum"},
        {"name": "Broccoli", "cat": "Vegetables", "base": 80, "unit": "1 Unit", "img": "https://placehold.co/400x400/green/white?text=Broccoli"},
        {"name": "Spinach", "cat": "Vegetables", "base": 20, "unit": "1 Bunch", "img": "https://placehold.co/400x400/green/white?text=Spinach"},
        {"name": "Cauliflower", "cat": "Vegetables", "base": 40, "unit": "1 Unit", "img": "https://placehold.co/400x400/white/black?text=Cauliflower"},
        {"name": "Cucumber", "cat": "Vegetables", "base": 30, "unit": "1 kg", "img": "https://placehold.co/400x400/green/white?text=Cucumber"},
        {"name": "Lemon", "cat": "Vegetables", "base": 10, "unit": "5 Units", "img": "https://placehold.co/400x400/yellow/black?text=Lemon"},
        {"name": "Ginger", "cat": "Vegetables", "base": 100, "unit": "250g", "img": "https://placehold.co/400x400/brown/white?text=Ginger"},
        {"name": "Garlic", "cat": "Vegetables", "base": 50, "unit": "250g", "img": "https://placehold.co/400x400/white/black?text=Garlic"},
        {"name": "Green Chillies", "cat": "Vegetables", "base": 15, "unit": "100g", "img": "https://placehold.co/400x400/green/white?text=Chillies"},
        {"name": "Sweet Potato", "cat": "Vegetables", "base": 45, "unit": "1 kg", "img": "https://placehold.co/400x400/orange/white?text=Sweet+Potato"},
        {"name": "Radish", "cat": "Vegetables", "base": 25, "unit": "1 kg", "img": "https://placehold.co/400x400/white/black?text=Radish"},
        {"name": "Beetroot", "cat": "Vegetables", "base": 40, "unit": "1 kg", "img": "https://placehold.co/400x400/purple/white?text=Beetroot"},
        
        # Fruits
        {"name": "Fuji Apples", "cat": "Fruits", "base": 180, "unit": "1 kg", "img": "https://www.themealdb.com/images/ingredients/Apple.png"},
        {"name": "Banana", "cat": "Fruits", "base": 60, "unit": "1 Dozen", "img": "https://www.themealdb.com/images/ingredients/Banana.png"},
        {"name": "Orange", "cat": "Fruits", "base": 120, "unit": "1 kg", "img": "https://www.themealdb.com/images/ingredients/Orange.png"},
        {"name": "Grapes", "cat": "Fruits", "base": 90, "unit": "1 kg", "img": "https://www.themealdb.com/images/ingredients/Grapes.png"},
        {"name": "Pomegranate", "cat": "Fruits", "base": 220, "unit": "1 kg", "img": "https://www.themealdb.com/images/ingredients/Pomegranate.png"},
        {"name": "Papaya", "cat": "Fruits", "base": 50, "unit": "1 Unit", "img": "https://www.themealdb.com/images/ingredients/Papaya.png"},
        {"name": "Watermelon", "cat": "Fruits", "base": 80, "unit": "1 Unit", "img": "https://www.themealdb.com/images/ingredients/Watermelon.png"},
        {"name": "Pineapple", "cat": "Fruits", "base": 90, "unit": "1 Unit", "img": "https://www.themealdb.com/images/ingredients/Pineapple.png"},
        {"name": "Mango", "cat": "Fruits", "base": 300, "unit": "1 kg", "img": "https://www.themealdb.com/images/ingredients/Mango.png"},
        {"name": "Kiwi", "cat": "Fruits", "base": 150, "unit": "3 Units", "img": "https://www.themealdb.com/images/ingredients/Kiwi.png"},
        {"name": "Strawberry", "cat": "Fruits", "base": 120, "unit": "250g", "img": "https://www.themealdb.com/images/ingredients/Strawberries.png"},
        {"name": "Pear", "cat": "Fruits", "base": 160, "unit": "1 kg", "img": "https://www.themealdb.com/images/ingredients/Pear.png"},
        {"name": "Plum", "cat": "Fruits", "base": 140, "unit": "500g", "img": "https://www.themealdb.com/images/ingredients/Plum.png"},
        {"name": "Peach", "cat": "Fruits", "base": 180, "unit": "1 kg", "img": "https://www.themealdb.com/images/ingredients/Peach.png"},
        {"name": "Dragon Fruit", "cat": "Fruits", "base": 90, "unit": "1 Unit", "img": "https://www.themealdb.com/images/ingredients/Dragon%20Fruit.png"},
        {"name": "Blueberry", "cat": "Fruits", "base": 400, "unit": "125g", "img": "https://www.themealdb.com/images/ingredients/Blueberries.png"},
        {"name": "Raspberry", "cat": "Fruits", "base": 450, "unit": "125g", "img": "https://www.themealdb.com/images/ingredients/Raspberries.png"},
        {"name": "Avocado", "cat": "Fruits", "base": 200, "unit": "1 Unit", "img": "https://www.themealdb.com/images/ingredients/Avocado.png"},
        
        # Dairy
        {"name": "Amul Gold Milk", "cat": "Dairy", "base": 64, "unit": "1 Ltr", "img": "https://placehold.co/400x400/white/blue?text=Milk"},
        {"name": "Paneer", "cat": "Dairy", "base": 120, "unit": "200g", "img": "https://placehold.co/400x400/white/orange?text=Paneer"},
        {"name": "Butter", "cat": "Dairy", "base": 56, "unit": "100g", "img": "https://placehold.co/400x400/yellow/white?text=Butter"},
        {"name": "Cheese Slices", "cat": "Dairy", "base": 140, "unit": "1 Packet", "img": "https://placehold.co/400x400/yellow/orange?text=Cheese"},
        {"name": "Greek Yogurt", "cat": "Dairy", "base": 45, "unit": "100g", "img": "https://placehold.co/400x400/white/blue?text=Yogurt"},
        
        # Eggs
        {"name": "Brown Eggs", "cat": "Eggs", "base": 90, "unit": "6 Units", "img": "https://placehold.co/400x400/brown/white?text=Eggs"},
        {"name": "White Eggs", "cat": "Eggs", "base": 70, "unit": "6 Units", "img": "https://placehold.co/400x400/white/black?text=Eggs"},
        {"name": "Organic Eggs", "cat": "Eggs", "base": 120, "unit": "6 Units", "img": "https://placehold.co/400x400/orange/white?text=Eggs"},
        {"name": "Quail Eggs", "cat": "Eggs", "base": 150, "unit": "12 Units", "img": "https://placehold.co/400x400/white/black?text=Eggs"},
        {"name": "Free Range Eggs", "cat": "Eggs", "base": 110, "unit": "6 Units", "img": "https://placehold.co/400x400/white/black?text=Eggs"},
        
        # Snacks
        {"name": "Potato Chips", "cat": "Snacks & Munchies", "base": 20, "unit": "1 Packet", "img": "https://placehold.co/400x400/yellow/black?text=Chips"},
        {"name": "Chocolate", "cat": "Snacks & Munchies", "base": 50, "unit": "1 Bar", "img": "https://placehold.co/400x400/brown/white?text=Chocolate"},
        {"name": "Biscuits", "cat": "Snacks & Munchies", "base": 30, "unit": "1 Packet", "img": "https://placehold.co/400x400/brown/white?text=Biscuits"},
        {"name": "Nachos", "cat": "Snacks & Munchies", "base": 45, "unit": "1 Packet", "img": "https://placehold.co/400x400/orange/black?text=Nachos"},
        {"name": "Roasted Almonds", "cat": "Snacks & Munchies", "base": 250, "unit": "200g", "img": "https://placehold.co/400x400/brown/white?text=Almonds"},
        
        # Atta & Flour
        {"name": "Wheat Atta", "cat": "Atta & Flour", "base": 350, "unit": "5 kg", "img": "https://placehold.co/400x400/white/brown?text=Atta"},
        {"name": "Maida", "cat": "Atta & Flour", "base": 50, "unit": "1 kg", "img": "https://placehold.co/400x400/white/black?text=Maida"},
        {"name": "Besan", "cat": "Atta & Flour", "base": 80, "unit": "1 kg", "img": "https://placehold.co/400x400/yellow/brown?text=Besan"},
        {"name": "Rice Flour", "cat": "Atta & Flour", "base": 60, "unit": "1 kg", "img": "https://placehold.co/400x400/white/black?text=Rice+Flour"},
        {"name": "Corn Flour", "cat": "Atta & Flour", "base": 40, "unit": "500g", "img": "https://placehold.co/400x400/white/black?text=Corn+Flour"},
        
        # Rice
        {"name": "Basmati Rice", "cat": "Rice", "base": 95, "unit": "1 kg", "img": "https://placehold.co/400x400/white/black?text=Rice"},
        {"name": "Brown Rice", "cat": "Rice", "base": 120, "unit": "1 kg", "img": "https://placehold.co/400x400/brown/white?text=Rice"},
        {"name": "Sona Masoorie", "cat": "Rice", "base": 65, "unit": "1 kg", "img": "https://placehold.co/400x400/white/black?text=Rice"},
        {"name": "Jasmine Rice", "cat": "Rice", "base": 110, "unit": "1 kg", "img": "https://placehold.co/400x400/white/black?text=Rice"},
        {"name": "Red Rice", "cat": "Rice", "base": 130, "unit": "1 kg", "img": "https://placehold.co/400x400/red/white?text=Rice"},
        
        # Dal & Pulses
        {"name": "Toor Dal", "cat": "Dal & Pulses", "base": 160, "unit": "1 kg", "img": "https://placehold.co/400x400/yellow/black?text=Dal"},
        {"name": "Moong Dal", "cat": "Dal & Pulses", "base": 140, "unit": "1 kg", "img": "https://placehold.co/400x400/yellow/black?text=Dal"},
        {"name": "Masoor Dal", "cat": "Dal & Pulses", "base": 110, "unit": "1 kg", "img": "https://placehold.co/400x400/orange/black?text=Dal"},
        {"name": "Chana Dal", "cat": "Dal & Pulses", "base": 90, "unit": "1 kg", "img": "https://placehold.co/400x400/yellow/black?text=Dal"},
        {"name": "Urad Dal", "cat": "Dal & Pulses", "base": 130, "unit": "1 kg", "img": "https://placehold.co/400x400/white/black?text=Dal"},
        {"name": "Kabuli Chana", "cat": "Dal & Pulses", "base": 100, "unit": "1 kg", "img": "https://placehold.co/400x400/white/black?text=Dal"},
    ]

    for p in products_data:
        prod, created = Product.objects.get_or_create(
            name=p['name'],
            defaults={
                'category': cat_map[p['cat']],
                'base_price': Decimal(str(p['base'])),
                'unit': p['unit'],
                'slug': slugify(p['name']),
                'image_url': p['img']
            }
        )
        
        # Update existing items with images even if they already exist
        if not created:
            prod.image_url = p['img']
            prod.save()
        
        # Ensure category is correct even if product existed
        if not created and prod.category != cat_map[p['cat']]:
            prod.category = cat_map[p['cat']]
            prod.save()
        
        # Add Platform Prices
        for plat in plats:
            variation = random.uniform(-5, 5)
            PlatformPrice.objects.get_or_create(
                product=prod,
                platform=plat,
                defaults={'price': Decimal(str(round(p['base'] + variation, 2)))}
            )

    print("Data population complete!")

if __name__ == "__main__":
    populate()
