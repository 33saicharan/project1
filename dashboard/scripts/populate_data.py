import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'grocery_aggregator.settings')
django.setup()

from products.models import Category, Product, Platform, PlatformPrice
from decimal import Decimal

def populate():
    # 1. Categories
    cat_icons = {
        'Fruits': 'fa-apple-alt',
        'Vegetables': 'fa-carrot',
        'Dairy & Breakfast': 'fa-cheese',
        'Kitchen Staples': 'fa-seedling',
        'Snacks & Munchies': 'fa-cookie'
    }
    
    categories = {}
    for name, icon in cat_icons.items():
        c, _ = Category.objects.get_or_create(name=name, defaults={'icon': icon})
        categories[name] = c

    # 2. Platforms
    platforms_data = [
        ('Amazon Fresh', '#232f3e'),
        ('Zepto', '#8e44ad'),
        ('Magicpin', '#e67e22'),
        ('Blinkit', '#f1c40f'),
        ('Flipkart Grocery', '#2874f0'),
        ('Swiggy Instamart', '#e67e22'),
        ('Zomato', '#cb202d')
    ]
    
    platform_objs = {}
    for name, color in platforms_data:
        p, _ = Platform.objects.update_or_create(name=name, defaults={'color': color})
        platform_objs[name] = p

    # 3. Products Data (Name, Category, Base Price, Unit, Description, ImageURL)
    products_to_add = [
        # Fruits
        ('Apple', 'Fruits', 180, '1 kg', 'Crisp and Juicy Red Apples', 'https://pngimg.com/uploads/apple/apple_PNG12439.png'),
        ('Banana', 'Fruits', 60, '12 pcs', 'Fresh Yellow Bananas', 'https://pngimg.com/uploads/banana/banana_PNG843.png'),
        ('Mango', 'Fruits', 250, '1 kg', 'Sweet Alphonso Mangoes', 'https://pngimg.com/uploads/mango/mango_PNG9.png'),
        
        # Vegetables
        ('Tomato', 'Vegetables', 40, '1 kg', 'Ripe Red Vine Tomatoes', 'https://pngimg.com/uploads/tomato/tomato_PNG12586.png'),
        ('Potato', 'Vegetables', 30, '1 kg', 'Daily Fresh Potatoes', 'https://pngimg.com/uploads/potato/potato_PNG491.png'),
        ('Carrot', 'Vegetables', 50, '1 kg', 'Crunchy Orange Carrots', 'https://pngimg.com/uploads/carrot/carrot_PNG4985.png'),
        ('Onion', 'Vegetables', 35, '1 kg', 'Fresh Red Onions', 'https://pngimg.com/uploads/onion/onion_PNG3821.png'),
        ('Spinach', 'Vegetables', 25, '1 bunch', 'Fresh Green Spinach', 'https://pngimg.com/uploads/spinach/spinach_PNG10.png'),
        ('Broccoli', 'Vegetables', 80, '1 unit', 'Fresh Green Broccoli', 'https://pngimg.com/uploads/broccoli/broccoli_PNG72.png'),
        ('Cauliflower', 'Vegetables', 60, '1 unit', 'Fresh White Cauliflower', 'https://pngimg.com/uploads/cauliflower/cauliflower_PNG12686.png'),
        ('Capsicum', 'Vegetables', 90, '1 kg', 'Fresh Green Capsicum', 'https://pngimg.com/uploads/capsicum/capsicum_PNG28.png'),

        
        # Dairy
        ('Milk', 'Dairy & Breakfast', 65, '1 L', 'Fresh Farm Whole Milk', 'https://pngimg.com/uploads/milk/milk_PNG12738.png'),
        ('Cheese', 'Dairy & Breakfast', 120, '200 g', 'Creamy Processed Cheese', 'https://pngimg.com/uploads/cheese/cheese_PNG25299.png'),
        ('Yogurt', 'Dairy & Breakfast', 45, '400 g', 'Thick and Creamy Yogurt', 'https://pngimg.com/uploads/yogurt/yogurt_PNG15219.png'),
        
        # Staples
        ('Rice', 'Kitchen Staples', 90, '1 kg', 'Premium Basmati Rice', 'https://pngimg.com/uploads/rice/rice_PNG14.png'),
        ('Sugar', 'Kitchen Staples', 45, '1 kg', 'Refined White Sugar', 'https://pngimg.com/uploads/sugar/sugar_PNG15234.png'),
        
        # Snacks
        ('Chocolate Bar', 'Snacks & Munchies', 45, '1 unit', 'Fresh/Authentic Chocolate Bar', 'https://pngimg.com/uploads/chocolate/chocolate_PNG8.png'),
        ('Cookies', 'Snacks & Munchies', 80, '1 pack', 'Crunchy Butter Cookies', 'https://pngimg.com/uploads/cookie/cookie_PNG71.png'),
    ]

    import random
    for name, cat_name, b_price, unit, desc, img_url in products_to_add:
        product, _ = Product.objects.update_or_create(
            name=name,
            defaults={
                'category': categories[cat_name],
                'description': desc,
                'base_price': Decimal(b_price),
                'default_unit': unit,
                # We save URL to image field if it's meant to be a path, 
                # but since we don't have local files, we'll store URL in description or a new field if needed.
                # Actually, ImageField expects a file. Let's use image_url for now in the model if we can.
            }
        )
        # Note: In a real app, we'd download the image. For this demo, we'll modify views to handle URLs.
        # Storing img_url in a separate hidden property or abusing the image field for now.
        product.image_url = img_url # Temporary hack for the demo
        product.save()

        # Add Prices for each platform with slight variation
        for p_name, p_obj in platform_objs.items():
            variation = Decimal(str(round(random.uniform(0.9, 1.1), 2)))
            PlatformPrice.objects.update_or_create(
                product=product,
                platform=p_obj,
                defaults={'price': Decimal(b_price) * variation, 'in_stock': True}
            )

    print("Successfully populated data!")

if __name__ == '__main__':
    populate()
