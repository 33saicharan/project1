import random
import os
import requests
from django.core.cache import cache
from decimal import Decimal

class ProductsAPIService:
    """
    Service layer to fetch product data from Pexels API and mock sources.
    Handles dynamic image fetching with refined grocery-focused queries.
    """
    
    # Standard fallback if API fails
    DEFAULT_IMAGE = "https://cdn-icons-png.flaticon.com/512/679/679922.png"
    PEXELS_API_URL = "https://api.pexels.com/v1/search"

    # BRAND METADATA (Internal Knowledge Base)
    BRAND_METADATA = {
        "India Gate": {"premium": 1.25, "categories": ["Rice/Grains"]},
        "Daawat": {"premium": 1.20, "categories": ["Rice/Grains"]},
        "Kohinoor": {"premium": 1.15, "categories": ["Rice/Grains"]},
        "Lal Qilla": {"premium": 1.30, "categories": ["Rice/Grains"]},
        "Fortune": {"premium": 1.05, "categories": ["Staples"]},
        "Gold Drop": {"premium": 1.02, "categories": ["Staples"]},
        "24 Mantra Organic": {"premium": 1.45, "categories": ["Staples", "Organic"]},
        "Amul": {"premium": 1.10, "categories": ["Dairy"]},
        "Mother Dairy": {"premium": 1.08, "categories": ["Dairy"]},
        "Nandini": {"premium": 1.05, "categories": ["Dairy"]},
        "Heritage Foods": {"premium": 1.07, "categories": ["Dairy"]},
        "Milky Mist": {"premium": 1.15, "categories": ["Dairy"]},
        "Tata Sampann": {"premium": 1.20, "categories": ["Staples"]},
        "Aashirvaad": {"premium": 1.12, "categories": ["Staples"]},
        "Patanjali": {"premium": 1.00, "categories": ["Staples", "Ayurvedic"]},
        "Saffola": {"premium": 1.18, "categories": ["Staples"]},
        "Fresho": {"premium": 0.95, "categories": ["Vegetables", "Fruits", "Private Label"]},
    }

    PLATFORM_METADATA = {
        "Amazon": {"markup": 1.0, "delivery": "Next Day"},
        "Zepto": {"markup": 1.08, "delivery": "10 Mins"},
        "Blinkit": {"markup": 1.07, "delivery": "12 Mins"},
        "BigBasket": {"markup": 0.98, "delivery": "Slot Based"},
        "Swiggy Instamart": {"markup": 1.09, "delivery": "15 Mins"},
    }

    # CENTRALIZED MOCK CATALOG
    MOCK_PRODUCTS = {
        "vegetables": [
                {"name": "Potato", "unit": "1 kg", "base_price": Decimal("30.00")},
                {"name": "Tomato", "unit": "1 kg", "base_price": Decimal("40.00")},
                {"name": "Onion", "unit": "1 kg", "base_price": Decimal("35.00")},
                {"name": "Red Capsicum", "unit": "250g", "base_price": Decimal("60.00")},
                {"name": "Yellow Capsicum", "unit": "250g", "base_price": Decimal("65.00")},
                {"name": "Garlic", "unit": "250g", "base_price": Decimal("50.00")},
                {"name": "Green Chillies", "unit": "100g", "base_price": Decimal("15.00")},
                {"name": "Cauliflower", "unit": "1 Unit", "base_price": Decimal("40.00")},
                {"name": "Lemon", "unit": "1 Unit", "base_price": Decimal("10.00")},
                {"name": "Ginger", "unit": "250g", "base_price": Decimal("100.00")},
                {"name": "Cabbage", "unit": "1 Unit", "base_price": Decimal("30.00")},
                {"name": "Lady Finger", "unit": "500g", "base_price": Decimal("40.00")},
                {"name": "Carrot", "unit": "500g", "base_price": Decimal("30.00")},
                {"name": "Cucumber", "unit": "1 kg", "base_price": Decimal("40.00")},
                {"name": "Spinach", "unit": "1 Bunch", "base_price": Decimal("20.00")},
                {"name": "Bottle Gourd", "unit": "1 Unit", "base_price": Decimal("30.00")},
                {"name": "Bitter Gourd", "unit": "500g", "base_price": Decimal("40.00")},
                {"name": "Radish", "unit": "500g", "base_price": Decimal("30.00")},
                {"name": "Beetroot", "unit": "500g", "base_price": Decimal("35.00")},
                {"name": "Sweet Potato", "unit": "500g", "base_price": Decimal("40.00")},
            ],
            "fruits": [
                {"name": "Apple", "unit": "1 kg", "base_price": Decimal("180.00")},
                {"name": "Banana", "unit": "1 Dozen", "base_price": Decimal("60.00")},
                {"name": "Mango", "unit": "1 kg", "base_price": Decimal("250.00")},
                {"name": "Orange", "unit": "1 kg", "base_price": Decimal("120.00")},
                {"name": "Grapes", "unit": "1 kg", "base_price": Decimal("90.00")},
                {"name": "Papaya", "unit": "1 Unit", "base_price": Decimal("50.00")},
                {"name": "Pineapple", "unit": "1 Unit", "base_price": Decimal("80.00")},
                {"name": "Watermelon", "unit": "1 Unit", "base_price": Decimal("60.00")},
                {"name": "Muskmelon", "unit": "1 Unit", "base_price": Decimal("50.00")},
                {"name": "Pomegranate", "unit": "1 kg", "base_price": Decimal("200.00")},
                {"name": "Kiwi", "unit": "3 Units", "base_price": Decimal("100.00")},
                {"name": "Guava", "unit": "1 kg", "base_price": Decimal("60.00")},
                {"name": "Pear", "unit": "1 kg", "base_price": Decimal("150.00")},
                {"name": "Strawberries", "unit": "200g", "base_price": Decimal("120.00")},
            ],
            "dairy": [
                {"name": "Amul Gold Milk", "unit": "1 Ltr", "base_price": Decimal("66.00")},
                {"name": "Mother Dairy Milk", "unit": "1 Ltr", "base_price": Decimal("64.00")},
                {"name": "Nandini Milk", "unit": "1 Ltr", "base_price": Decimal("62.00")},
                {"name": "Amul Taaza Milk", "unit": "1 Ltr", "base_price": Decimal("54.00")},
                {"name": "Amul Cow Milk", "unit": "1 Ltr", "base_price": Decimal("56.00")},
                {"name": "Amul Paneer", "unit": "200g", "base_price": Decimal("120.00")},
                {"name": "Milky Mist Paneer", "unit": "200g", "base_price": Decimal("130.00")},
                {"name": "Mother Dairy Paneer", "unit": "200g", "base_price": Decimal("110.00")},
                {"name": "Amul Butter", "unit": "100g", "base_price": Decimal("56.00")},
                {"name": "Amul Butter", "unit": "500g", "base_price": Decimal("275.00")},
                {"name": "Amul Cheese Slices", "unit": "200g", "base_price": Decimal("140.00")},
                {"name": "Britannia Cheese", "unit": "200g", "base_price": Decimal("130.00")},
                {"name": "Amul Masti Dahi", "unit": "400g", "base_price": Decimal("35.00")},
                {"name": "Mother Dairy Dahi", "unit": "400g", "base_price": Decimal("32.00")},
                {"name": "Milky Mist Curd", "unit": "400g", "base_price": Decimal("38.00")},
            ],
            "staples": [
                {"name": "Fortune Sunlite Oil", "unit": "1 Ltr", "base_price": Decimal("140.00")},
                {"name": "Gold Drop Oil", "unit": "1 Ltr", "base_price": Decimal("135.00")},
                {"name": "Saffola Gold Oil", "unit": "1 Ltr", "base_price": Decimal("165.00")},
                {"name": "Freedom Sunflower Oil", "unit": "1 Ltr", "base_price": Decimal("130.00")},
                {"name": "Fortune Mustard Oil", "unit": "1 Ltr", "base_price": Decimal("150.00")},
                {"name": "Tata Salt", "unit": "1 kg", "base_price": Decimal("28.00")},
                {"name": "Aashirvaad Salt", "unit": "1 kg", "base_price": Decimal("25.00")},
                {"name": "Tata Sugar", "unit": "1 kg", "base_price": Decimal("50.00")},
                {"name": "Madhur Sugar", "unit": "1 kg", "base_price": Decimal("55.00")},
                {"name": "24 Mantra Jaggery", "unit": "1 kg", "base_price": Decimal("80.00")},
            ],
            "rice": [
                {"name": "India Gate Basmati Rice", "unit": "5 kg", "base_price": Decimal("650.00")},
                {"name": "Daawat Rozana Rice", "unit": "5 kg", "base_price": Decimal("450.00")},
                {"name": "Kohinoor Basmati Rice", "unit": "5 kg", "base_price": Decimal("580.00")},
                {"name": "Lal Qilla Rice", "unit": "5 kg", "base_price": Decimal("720.00")},
                {"name": "Fortune Basmati Rice", "unit": "5 kg", "base_price": Decimal("550.00")},
                {"name": "India Gate Tibar Rice", "unit": "5 kg", "base_price": Decimal("480.00")},
                {"name": "India Gate Dubar Rice", "unit": "5 kg", "base_price": Decimal("420.00")},
                {"name": "Daawat Super Basmati", "unit": "1 kg", "base_price": Decimal("150.00")},
                {"name": "India Gate Classic", "unit": "1 kg", "base_price": Decimal("180.00")},
                {"name": "Sona Masoori Rice", "unit": "5 kg", "base_price": Decimal("350.00")},
                {"name": "Idli Rice", "unit": "5 kg", "base_price": Decimal("300.00")},
                {"name": "Brown Rice", "unit": "1 kg", "base_price": Decimal("100.00")},
            ],
            "atta": [
                {"name": "Aashirvaad Shudh Chakki Atta", "unit": "5 kg", "base_price": Decimal("245.00")},
                {"name": "Patanjali Whole Wheat Atta", "unit": "5 kg", "base_price": Decimal("230.00")},
                {"name": "Tata Sampann Atta", "unit": "5 kg", "base_price": Decimal("260.00")},
                {"name": "Fortune Chakki Fresh Atta", "unit": "5 kg", "base_price": Decimal("240.00")},
                {"name": "Aashirvaad Multigrain Atta", "unit": "5 kg", "base_price": Decimal("300.00")},
                {"name": "Pillsbury Chakki Atta", "unit": "5 kg", "base_price": Decimal("250.00")},
                {"name": "Nature Fresh Atta", "unit": "5 kg", "base_price": Decimal("220.00")},
                {"name": "Aashirvaad Select Atta", "unit": "5 kg", "base_price": Decimal("280.00")},
                {"name": "Rajdhani Besan", "unit": "1 kg", "base_price": Decimal("100.00")},
                {"name": "Fortune Besan", "unit": "1 kg", "base_price": Decimal("95.00")},
                {"name": "Tata Sampann Besan", "unit": "1 kg", "base_price": Decimal("110.00")},
                {"name": "Maida", "unit": "1 kg", "base_price": Decimal("50.00")},
                {"name": "Sooji", "unit": "1 kg", "base_price": Decimal("60.00")},
            ],
            "pulses": [
                {"name": "Tata Sampann Toor Dal", "unit": "1 kg", "base_price": Decimal("180.00")},
                {"name": "Tata Sampann Moong Dal", "unit": "1 kg", "base_price": Decimal("160.00")},
                {"name": "24 Mantra Organic Moong Dal", "unit": "1 kg", "base_price": Decimal("210.00")},
                {"name": "Tata Sampann Chana Dal", "unit": "1 kg", "base_price": Decimal("120.00")},
                {"name": "Fortune Toor Dal", "unit": "1 kg", "base_price": Decimal("170.00")},
                {"name": "Fortune Moong Dal", "unit": "1 kg", "base_price": Decimal("150.00")},
                {"name": "Urad Dal", "unit": "1 kg", "base_price": Decimal("160.00")},
                {"name": "Masoor Dal", "unit": "1 kg", "base_price": Decimal("140.00")},
                {"name": "Kabuli Chana", "unit": "1 kg", "base_price": Decimal("150.00")},
                {"name": "Rajma Chitra", "unit": "1 kg", "base_price": Decimal("140.00")},
                {"name": "Green Moong", "unit": "1 kg", "base_price": Decimal("130.00")},
                {"name": "Roasted Chana", "unit": "500g", "base_price": Decimal("80.00")},
                {"name": "Peanuts", "unit": "500g", "base_price": Decimal("100.00")},
            ],
            "eggs": [
                {"name": "Farm Fresh Eggs", "unit": "1 Dozen", "base_price": Decimal("85.00")},
                {"name": "Fresho Brown Eggs", "unit": "6 Units", "base_price": Decimal("60.00")},
                {"name": "Organic Cage Free Eggs", "unit": "6 Units", "base_price": Decimal("95.00")},
                {"name": "Hen Fruit White Eggs", "unit": "30 Units", "base_price": Decimal("200.00")},
                {"name": "Fresho White Eggs", "unit": "30 Units", "base_price": Decimal("180.00")},
                {"name": "Licious Brown Eggs", "unit": "6 Units", "base_price": Decimal("70.00")},
                {"name": "Hen Fruit Brown Eggs", "unit": "6 Units", "base_price": Decimal("65.00")},
                {"name": "Quail Eggs", "unit": "12 Units", "base_price": Decimal("120.00")},
            ],
            "snacks": [
                {"name": "Lay's Classic Salted", "unit": "50g", "base_price": Decimal("20.00")},
                {"name": "Kurkure Masala Munch", "unit": "90g", "base_price": Decimal("20.00")},
                {"name": "Haldiram's Alu Bhujia", "unit": "200g", "base_price": Decimal("50.00")},
                {"name": "Doritos Nacho Cheese", "unit": "60g", "base_price": Decimal("35.00")},
                {"name": "Pringles Original", "unit": "100g", "base_price": Decimal("100.00")},
                {"name": "Lay's Magic Masala", "unit": "50g", "base_price": Decimal("20.00")},
                {"name": "Haldiram's Bhujia Sev", "unit": "200g", "base_price": Decimal("50.00")},
                {"name": "Bingo Mad Angles", "unit": "70g", "base_price": Decimal("20.00")},
                {"name": "Parle-G Biscuits", "unit": "100g", "base_price": Decimal("10.00")},
                {"name": "Oreo Vanilla", "unit": "120g", "base_price": Decimal("30.00")},
                {"name": "Dark Fantasy", "unit": "75g", "base_price": Decimal("40.00")},
                {"name": "Maggi Noodles", "unit": "280g", "base_price": Decimal("45.00")},
                {"name": "Top Ramen Curry", "unit": "280g", "base_price": Decimal("42.00")},
                {"name": "Kissan Tomato Ketchup", "unit": "500g", "base_price": Decimal("60.00")},
                {"name": "Maggi Hot & Sweet", "unit": "500g", "base_price": Decimal("65.00")},
                {"name": "Nutella", "unit": "350g", "base_price": Decimal("350.00")},
                {"name": "Peanut Butter", "unit": "350g", "base_price": Decimal("150.00")},
            ]
    }

    @staticmethod
    def _fetch_pexels_image(query):
        """
        Internal helper to fetch a single high-quality image URL from Pexels.
        Uses refined queries for exact product matching.
        """
        api_key = os.environ.get('PEXELS_API_KEY')
        if not api_key:
            return None
            
        cache_key = f"pexels_image_{query.lower().replace(' ', '_')}"
        cached_url = cache.get(cache_key)
        if cached_url:
            return cached_url
            
        headers = {'Authorization': api_key}
        params = {
            'query': query,
            'per_page': 1,
            'orientation': 'square'
        }
        
        try:
            response = requests.get(
                ProductsAPIService.PEXELS_API_URL, 
                headers=headers, 
                params=params, 
                timeout=5
            )
            response.raise_for_status()
            data = response.json()
            
            if data.get('photos'):
                # Extract original or large size
                url = data['photos'][0]['src']['large']
                # Cache for a month since product images don't change often
                cache.set(cache_key, url, 2592000) 
                return url
        except Exception:
            pass
            
        return None

    @staticmethod
    def _verify_image_url(url):
        """
        Verify if a URL actually returns an image. Caches the result to avoid lag.
        """
        cache_key = f"verify_url_{url}"
        cached_status = cache.get(cache_key)
        if cached_status is not None:
            return cached_status
            
        try:
            # Using HEAD request for speed
            response = requests.head(url, timeout=2, allow_redirects=True)
            is_valid = response.status_code == 200
            cache.set(cache_key, is_valid, 86400) # Cache verification for 24h
            return is_valid
        except Exception:
            return False

    @staticmethod
    def get_products_by_category(category_name):
        """
        Fetches products for a category, enriching metadata with exact ingredient images.
        """
        cat_key = category_name.lower().strip()
        
        # Mapping DB/UI names to internal data keys
        CATEGORY_MAPPING = {
            "snacks & munchies": "snacks",
            "atta & flour": "atta",
            "dal & pulses": "pulses",
            "rice": "rice",
            "eggs": "eggs",
            "staples": "staples",
            "dairy": "dairy",
            "vegetables": "vegetables",
            "fruits": "fruits"
        }
        
        internal_key = CATEGORY_MAPPING.get(cat_key, cat_key)
            
        raw_list = ProductsAPIService.MOCK_PRODUCTS.get(internal_key, [])
        enriched_products = []
        
        for p in raw_list:
            # IMPORTANT: Deep copy/clone to avoid modifying shared MOCK_PRODUCTS state
            product_data = p.copy()
            product_data['image_url'] = ProductsAPIService.get_product_image(p['name'])
            product_data['brand'] = ProductsAPIService._detect_brand(p['name'])
            enriched_products.append(product_data)
            
        return enriched_products

    @staticmethod
    def get_all_products():
        """
        Fetches all mock products across all categories.
        """
        all_products = []
        for category, items in ProductsAPIService.MOCK_PRODUCTS.items():
            for p in items:
                # Clone/Enrich to avoid modifying original
                product_data = p.copy()
                product_data['category'] = {'name': category.title()} # Mimic DB category object
                product_data['image_url'] = ProductsAPIService.get_product_image(p['name'])
                product_data['brand'] = ProductsAPIService._detect_brand(p['name'])
                all_products.append(product_data)
        return all_products

    @staticmethod
    def _detect_brand(name):
        for brand in ProductsAPIService.BRAND_METADATA.keys():
            if brand.lower() in name.lower():
                return brand
        return "Generic"

    @staticmethod
    def _normalize_product_name(product_name):
        """
        Enhanced normalization for Indian grocery names and variants.
        """
        name = product_name.lower().strip()
        
        # Strip all brands from name to get base product
        for brand in ProductsAPIService.BRAND_METADATA.keys():
            name = name.replace(brand.lower(), "").strip()
        
        # Stop words to strip
        to_strip = [
            "fresh", "organic", "fuji", "alphonso",
            "premium", "whole", "split", "washed", "roasted", "salted",
            "shudh", "chakki", "rozana", "sunlite", "gold"
        ]
        
        # Priority overrides for multi-word items
        if "wheat atta" in name or "atta" in name: return "wheat atta"
        if "toor dal" in name or "tur dal" in name: return "toor dal"
        if "moong dal" in name: return "moong dal"
        if "basmati rice" in name or "basmati" in name: return "basmati rice"
        
        # Simple mapping for common variants
        if "capsicum" in name: 
            if "red" in name: return "red capsicum"
            if "yellow" in name: return "yellow capsicum"
            return "capsicum"

        if "milk" in name: return "milk"
        if "paneer" in name: return "paneer"
        if "oil" in name: return "cooking oil"
        if "potato" in name and "sweet" not in name: return "potato"
        if "tomato" in name: return "tomato"
        if "onion" in name: return "onion"
        
        # Default: strip brands and return
        words = name.split()
        filtered_words = [w for w in words if w not in to_strip]
        
        return " ".join(filtered_words) if filtered_words else name

    @staticmethod
    def fetch_image(product_name, category_name="grocery"):
        """
        Deterministic image fetcher. 
        """
        original_name = product_name.strip()
        normalized_name = ProductsAPIService._normalize_product_name(original_name)
        category = category_name.lower().strip()
        
        cache_key = f"controlled_img_v4_{normalized_name.replace(' ', '_')}_{category}"
        cached_img = cache.get(cache_key)
        if cached_img:
            return cached_img

        # 1. CONTROLLED PRODUCT -> IMAGE MAPPING (High-quality PNGs)
        CONTROLLED_MAP = {
            "potato": "https://www.themealdb.com/images/ingredients/Potatoes.png",
            "tomato": "https://www.themealdb.com/images/ingredients/Tomato.png",
            "onion": "https://www.themealdb.com/images/ingredients/Onion.png",
            "garlic": "https://www.themealdb.com/images/ingredients/Garlic.png",
            "carrot": "https://www.themealdb.com/images/ingredients/Carrots.png",
            "ginger": "https://www.themealdb.com/images/ingredients/Ginger.png",
            "lemon": "https://www.themealdb.com/images/ingredients/Lemon.png",
            "capsicum": "https://www.themealdb.com/images/ingredients/Green%20Pepper.png",
            "red capsicum": "https://i.pinimg.com/736x/46/a9/e2/46a9e25b69865d525532cfeb8bab3b0f.jpg",
            "yellow capsicum": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT69JOinIVyWD5WaiRuwJki24Tek4YWtHRvnQ&s",
            "milk": "https://www.themealdb.com/images/ingredients/Milk.png",
            "paneer": "https://www.themealdb.com/images/ingredients/Paneer.png",
            "butter": "https://www.themealdb.com/images/ingredients/Butter.png",
            "basmati rice": "https://www.themealdb.com/images/ingredients/Basmati%20Rice.png",
            "wheat atta": "https://png.pngtree.com/png-clipart/20240905/original/pngtree-wheat-flour-and-grains-png-image_15943858.png",
            "toor dal": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQKAghrMgZnUvpoBD0up5Wil3JVaNdgKeJHKg&s",
            "moong dal": "https://www.themealdb.com/images/ingredients/Lentils.png",
            "cooking oil": "https://www.themealdb.com/images/ingredients/Vegetable%20Oil.png",
            "eggs": "https://www.themealdb.com/images/ingredients/Eggs.png",
            "salted snacks": "https://www.themealdb.com/images/ingredients/Potato%20Starch.png",
            "chips": "https://www.themealdb.com/images/ingredients/Potatoes.png",
            "atta": "https://png.pngtree.com/png-clipart/20240905/original/pngtree-wheat-flour-and-grains-png-image_15943858.png",
            
            # Additional Vegetables
            "green chillies": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQ-Klr-dLzek0BVv31MdMApvl_n0ow6dCTDEA&s",
            "cauliflower": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRZBdSLQJrzaP3vyNbhSdzdMEyvMr0tf07w7A&s",
            "cabbage": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS7joIqKDxG2aTS5sCHi3GxjTtkBzeYhVl9cA&s",
            "lady finger": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT-KqDg9eaprKoawGcb3YpyySNA-6-b9CvpSA&s",
            "cucumber": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcS-GJypulKq5cTPphQ4S5mgXFf4Rh313Vthyw&s",
            "spinach": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR9J874t5hj-JnGP5IT1Jd89msWpHKb0bL5Vg&s",
            "bottle gourd": "https://t3.ftcdn.net/jpg/04/51/71/04/360_F_451710427_nr8WeVO4k9tnh2QWcFaGv0sGb1kY6Lzb.jpg",
            "bitter gourd": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRoTSvQ6qry6YceYmq_NeD0vUGHwQ0vIooqiA&s",
            "radish": "https://static.vecteezy.com/system/resources/thumbnails/040/452/441/small/ai-generated-daikon-radish-isolated-on-transparent-background-free-png.png",
            "beetroot": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSCesb1FoJKZQnIwtDjVizbBG2T_E5vt3aRWA&s",
            "sweet potato": "https://wallpapers.com/images/hd/fresh-sweet-potatoes-isolated-3cb7sl3ptbtodw5s.jpg",

            # Fruits
            "apple": "https://png.pngtree.com/element_our/png/20181129/vector-illustration-of-fresh-red-apple-with-single-leaf-png_248312.jpg",
            "banana": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSw8nkHIJ_Afl3NucWPcGnnqP4XG5FCsc3mZg&s",
            "mango": "https://www.clipartmax.com/png/middle/217-2176619_mango-png-hd-images-hapus-mango.png",
            "orange": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRXV4Vadu_vzLTuFrPKlwcAkI1_7GzmemF6Gw&s",
            "grapes": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRZmuqAkNJjCSID5O_z3Cm5DulxWhUV3NFQpQ&s",
            "papaya": "https://img.freepik.com/free-photo/tasty-papaya-still-life_23-2151580898.jpg?semt=ais_user_personalization&w=740&q=80",
            "pineapple": "https://png.pngtree.com/png-clipart/20250123/original/pngtree-fresh-pineapple-with-slices-and-splash-of-juice-in-photorealistic-detail-png-image_20269263.png",
            "watermelon": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRdTHun33sKANDZZXpQCspPDK5mxGkkgv5yeQ&s",
            "muskmelon": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRRc2Xb_4lgy01p3KlkDR4RMMDlM-WjLv621A&s",
            "pomegranate": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQazPeGEOzB8k3jbxhtvC1fY4EbCn5ADqEwVA&s",
            "kiwi": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQV4w3gHXllreC_uXzSYOnMd64UPJmaJf15zw&s",
            "guava": "https://thumbs.dreamstime.com/b/beautiful-nature-guava-png-beautiful-nature-guava-png-342778498.jpg",
            "pear": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSRnt2JB_oUMRwytP3YJ0waie4YNFryg1tfaw&s",
            "strawberries": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR5Dlh4aM3R65jWndTN8ow8-jUjHf2cqwljRw&s",

            # Dairy
            "amul cheese slices": "https://m.media-amazon.com/images/I/71vM-znOuDL._AC_UF894,1000_QL80_.jpg",
            "britannia cheese": "https://media.britannia.co.in/small_Bri_Cheese_Slices_200g_3a28116e01.png",
            "amul masti dahi": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQkbTdx9t_LnwCisnGnVz2TmR-MAaANQr3_VA&s",
            "mother dairy dahi": "https://www.bbassets.com/media/uploads/p/l/40004532_8-mother-dairy-dahi-made-from-toned-milk.jpg",
            "milky mist curd": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR7HXkG6sYseDpyd7BZ0Ju-fH0jtrNWXQbW_w&s",

            # Staples & Atta
            "sooji": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRRP9rv6BBc66xqEOyAgPwofmH88jKhgwKnWg&s",
            "maida": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRy3xu_jeA-DSmDh82c86qOwVg_IyKUQf8wrQ&s",
            "tata sampann besan": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQJzuze9NIeMHxt_dth_bnb7MDdRHEjVi7TGg&s",
            "fortune besan": "https://dookan.com/cdn/shop/files/16nliYiDNPYrdSr3kLitiJeXLHZfPRhCg_22efae55-ab62-451a-9e63-492be99f1243.png?v=1755864013",
            "rajdhani besan": "https://assets.hyperpure.com/data/images/products/b1bd504acc22eb2d201341fd822e93b0.png",

            # Rice
            "daawat rozana rice": "https://www.daawat.com/media/images/product/thumbnail/rozana-gold-basmati-rice-1640955252.png",
            "lal qilla rice": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQ_hH91SPbSPnQcV0DzFV8C6uCJyB7iRfockw&s",
            "india gate tibar rice": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTbL0gvs7eVL-TiqGDl8RDR6JjCC6LMQ5CiKg&s",
            "india gate dubar rice": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT5TfprXIitCqqYTWE6jKQ55dl7jp8hplLgnA&s",
            "india gate classic": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT2RtkbPrkLKtlWDvJbIilKnvUVsoI6LncwuQ&s",
            "sona masoori rice": "https://www.indiagatefoods.com/wp-content/uploads/2025/05/sona-masoori-rice-30k-front.png",
            "idli rice": "https://theyaadhum.com/wp-content/uploads/2022/02/Idli-Rice-01.png",
            "brown rice": "https://img.pikbest.com/png-images/20241022/brown-rice-png-isolated-on-transparent-background-high-resolution_10991102.png!sw800",
            "india gate basmati rice": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR0cr-blz9-5NAUOHYLANJse3vkWSKfh6gCSA&s",
            "kohinoor basmati rice": "https://kohinoorindia.co.in/public/uploads/variants/1686297442-PV-THUMB.png",
            "fortune basmati rice": "https://www.fortunefoods.com/wp-content/uploads/2022/12/01_0019_Biryani-Special-1-Kg-01-FOP_1.png",
            "daawat super basmati": "https://m.media-amazon.com/images/I/61HcBkmH-UL._AC_UF350,350_QL80_.jpg",

            # Pulses
            "peanuts": "https://img.pikbest.com/png-images/20241022/peanuts-png-isolated-on-transparent-background-high-resolution_10991040.png!bw700",
            "roasted chana": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRv3ESn84j_o4Wnd6Y7V1g18PmHLfxgv36iYg&s",
            "green moong": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSqLl4VvwdQC9V-y-PWUw302MoiMMYsEKlP-w&s",
            "rajma chitra": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRgeUtdJdwG5jKSeRSGskK3uz_1_k27gBjH9g&s",
            "kabuli chana": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTXJ1p0SdXTiTZo1Zm7ufdyzQYBW0072ebl1Q&s",
            "masoor dal": "https://5.imimg.com/data5/SELLER/Default/2022/3/PT/IX/QK/25678939/masoor-dal-500x500.png",
            "urad dal": "https://www.punitproteins.com/files/catalog/product/Pulses/urad-dal.png",
            "fortune moong dal": "https://www.fortunefoods.com/wp-content/uploads/2023/07/Moong-dal-min.png",
            "tata sampann chana dal": "https://www.tatanutrikorner.com/cdn/shop/files/Tata-Sampann-Chana-Dal-500g--_FOP_-with-Sanjeev-kapoor_1.png?v=1748858294",
            "24 mantra organic moong dal": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTu_Esu2sHiaEYL2TM9Zv79Cj3sBx5Gdc_JXA&s",
            "tata sampann moong dal": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcR3bz4v83uMggR7U1uGeU6H77MGudtKv2YPgg&s",

            # Eggs
            "farm fresh eggs": "https://png.pngtree.com/png-vector/20240320/ourmid/pngtree-farm-fresh-eggs-in-wicker-basket-png-image_12022462.png",
            "fresho brown eggs": "https://png.pngtree.com/png-vector/20240203/ourmid/pngtree-brown-eggs-in-the-basket-png-file-png-image_11593870.png",
            "organic cage free eggs": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQaaHiiudMBQAoQHTJR4HSZBRirWPlAS20beA&s",
            "hen fruit white eggs": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQFz5_pUsnf1jGRZ4bKOKnHgeN1xQvoaq-0CA&s",
            "fresho white eggs": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQFz5_pUsnf1jGRZ4bKOKnHgeN1xQvoaq-0CA&s",
            "licious brown eggs": "https://instamart-media-assets.swiggy.com/swiggy/image/upload/fl_lossy,f_auto,q_auto,h_600/NI_CATALOG/IMAGES/CIW/2025/12/11/478129d8-df9f-4e7b-972f-3f0844cc7a69_6976_1.png",
            "hen fruit brown eggs": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQXvq5tKRN4ug-86UqhZucbrgb3VSImPVJZlw&s",
            "quail eggs": "https://static.vecteezy.com/system/resources/thumbnails/046/005/872/small/close-up-of-pile-of-quail-eggs-free-png.png",

            # Specific Branded Snacks
            "lay's classic salted": "https://m.media-amazon.com/images/I/61e+UwnsWwL.jpg",
            "kurkure masala munch": "https://m.media-amazon.com/images/I/817tDCgQIrL._AC_UF894,1000_QL80_.jpg",
            "haldiram's alu bhujia": "https://aapkabazar.co/_next/image?url=https%3A%2F%2Fimage.aapkabazar.co%2Fproduct%2F623%2F1757658122982.png%3Ftype%3Dpng&w=1080&q=75",
            "doritos nacho cheese": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcTc6eU9uPEkznF1It9jom4wJa1EVdqUSgTkwA&s",
            "pringles original": "https://t4.ftcdn.net/jpg/05/33/11/41/360_F_533114120_gsmzVTYPhNGHk4PV4ao41QtCP5iZTSH0.jpg",
            "lay's magic masala": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcT1b0obtXixoKS-UMd8ZHSneUvBF7roVIZDSA&s",
            "haldiram's bhujia sev": "https://www.haldirams.com/media/catalog/product/cache/71134970afb779eb7860339989626b7e/b/h/bhujiya_sev_200_front.jpg",
            "bingo mad angles": "https://aapkabazar.co/_next/image?url=https%3A%2F%2Fimage.aapkabazar.co%2Fproduct%2F6725%2F1725428865621.png&w=3840&q=75",
            "parle-g biscuits": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcRY17WPuAynezqxN1dJBqK2vJkQ7avAYUWoMw&s",
            "oreo vanilla": "https://assets.hyperpure.com/data/images/products/4036748a22e1969bd697a9f2509f2284.png",
            "dark fantasy": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQBMTy1tKSbmud4M3UEv3tRpPKvwMFhf1v1Gg&s",
            "maggi noodles": "https://i.pinimg.com/736x/8b/6d/83/8b6d83fb56ddb329d4656168533d6816.jpg",
            "top ramen curry": "https://aapkabazar.co/_next/image?url=https%3A%2F%2Fimage.aapkabazar.co%2Fproduct%2F5074%2F1715242377500.png&w=3840&q=75",
            "kissan tomato ketchup": "https://assets.unileversolutions.com/v1/87101562.png",
            "maggi hot & sweet": "https://gropharm.in/wp-content/uploads/2021/01/433.jpg",
            "nutella": "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcSVwKC5eXg39p9CfcKh4uh8ZKpKvdntQlpLzg&s",
            "peanut butter": "https://png.pngtree.com/png-vector/20231127/ourmid/pngtree-peanut-butter-png-image_10748037.png",
        }
        
        final_url = CONTROLLED_MAP.get(original_name.lower())
        
        # Check normalized name if branded didn't match
        if not final_url:
            final_url = CONTROLLED_MAP.get(normalized_name)
        
        # 2. DYNAMIC PEXELS FALLBACK
        if not final_url:
            query = f"{original_name} {category} isolated white background"
            final_url = ProductsAPIService._fetch_pexels_image(query)
            
        # 3. STATIC DEFAULT FALLBACK
        if not final_url:
            final_url = ProductsAPIService.DEFAULT_IMAGE
            
        cache.set(cache_key, final_url, 2592000)
        # print(f"DEBUG: {product_name} -> {final_url} (Pexels: {not bool(CONTROLLED_MAP.get(product_name.lower()) or CONTROLLED_MAP.get(normalized_name))})")
        return final_url

    @staticmethod
    def get_product_image(product_name):
        return ProductsAPIService.fetch_image(product_name)

    @staticmethod
    def get_platforms_with_prices(product_name, base_price=None):
        """
        Scalable Brand + Platform logic.
        Instead of random, it uses Brand Premium and Platform Markup.
        """
        brand = ProductsAPIService._detect_brand(product_name)
        brand_info = ProductsAPIService.BRAND_METADATA.get(brand, {"premium": 1.0})
        
        # 1. Base price detection (Priority: Mock Catalog -> DB -> Default)
        if not base_price:
            # 1a. Try Mock Catalog first (Source of truth for listed items)
            details = ProductsAPIService.get_product_details(product_name)
            
            # Use 'is_mock' flag to confirm it's a real catalog match
            if details.get('is_mock'):
                base = float(details.get('base_price', 100.0))
            else:
                # 1b. Try DB
                from products.models import Product
                product = Product.objects.filter(name__iexact=product_name).first()
                if product:
                    base = float(product.base_price)
                else:
                    base = 100.0 # Ultimate fallback
        else:
            base = float(base_price)

        # 2. Apply Brand Premium
        brand_adjusted_base = base * brand_info['premium']
        
        # Use seeded random for stability (Same product = same noise)
        stable_rng = random.Random(product_name)
        
        results = []
        for p_name, p_info in ProductsAPIService.PLATFORM_METADATA.items():
            # Apply Platform Markup
            final_price = round(brand_adjusted_base * p_info['markup'], 2)
            
            # Add small noise for "Real-time" feel but make it stable
            noise = stable_rng.uniform(-0.5, 0.5)
            final_price = round(final_price + noise, 2)
            
            results.append({
                'platform': p_name,
                'price': Decimal(str(final_price)),
                'delivery_info': p_info['delivery'],
                'in_stock': True
            })
            
        # Sort by price ascending
        results.sort(key=lambda x: x['price'])
        return results

    @staticmethod
    def get_product_details(product_name):
        """
        Fetches exact details for a product name by scanning categories.
        """
        node_name = product_name.lower().strip()
        
        # Search ALL categories dynamically from MOCK_PRODUCTS
        for cat in ProductsAPIService.MOCK_PRODUCTS.keys():
            products = ProductsAPIService.get_products_by_category(cat)
            for p in products:
                # Check for exact match or name containment to handle variants
                p_name_low = p['name'].strip().lower()
                if p_name_low == node_name or node_name in p_name_low or p_name_low in node_name:
                    p_copy = p.copy()
                    p_copy['is_mock'] = True
                    return p_copy
        
        return {
            "name": product_name,
            "image_url": ProductsAPIService.get_product_image(product_name),
            "unit": "1 unit",
            "base_price": Decimal("50.00"),
            "brand": ProductsAPIService._detect_brand(product_name),
            "is_mock": False
        }
