from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from .models import Product
from category.models import Category
from aggregator.services import PriceAggregatorService
from aggregator.services.products_api import ProductsAPIService

def product_list(request):
    category_id = request.GET.get('category')
    
    # Fetch all aggregated products
    products = ProductsAPIService.get_all_products()
    
    # Filter by category if selected
    if category_id:
        try:
            category_obj = Category.objects.get(id=category_id)
            cat_name = category_obj.name.lower().strip()
            # Filter logic: Check if mock product category matches selected category
            # Mock products category is a dict {'name': 'Vegetables'}
            products = [p for p in products if p['category']['name'].lower() == cat_name]
        except Category.DoesNotExist:
            products = []

    categories = Category.objects.all()
    
    # We pass the list of dicts. The template needs to handle them.
    return render(request, 'products/list.html', {
        'products': products,
        'categories': categories
    })

def product_detail(request, slug):
    product = get_object_or_404(Product, slug=slug)
    # Enrich with API data for visuals
    api_data = ProductsAPIService.get_product_details(product.name)
    if api_data:
        product.image_url = api_data.get('image_url')
    else:
        product.image_url = ProductsAPIService.FALLBACK_IMAGE

    # Fetch mock prices for this product
    prices = PriceAggregatorService.fetch_mock_prices(product.name)
    cheapest = prices[0] if prices else None
    
    return render(request, 'products/detail.html', {
        'product': product,
        'prices': prices,
        'cheapest': cheapest
    })

def api_product_list(request):
    category_name = request.GET.get('category')
    query = request.GET.get('q')
    
    products = Product.objects.all()
    if category_name:
        products = products.filter(category__name__icontains=category_name)
    if query:
        products = products.filter(name__icontains=query)
    
    results = []
    for p in products:
        results.append({
            'name': p.name,
            'product_name': p.name, # For JS compatibility
            'category': p.category.name,
            'price': float(p.base_price),
            'unit': p.unit,
            'unit_type': 'weight', # Default
            'image': p.image.url if p.image else (p.image_url or "https://via.placeholder.com/150"),
            'url': f"/products/product/{p.slug}/",
            'platform': "Smart Grocery",
            'in_stock': True
        })
    
    return JsonResponse({'results': results})

def api_product_details(request):
    name = request.GET.get('name')
    if not name:
        return JsonResponse({'error': 'No name provided'}, status=400)
        
    product = Product.objects.filter(name__iexact=name).first()
    if not product:
        # Fallback for mock engine if product not in DB
        prices = PriceAggregatorService.fetch_mock_prices(name)
        return JsonResponse({
            'name': name,
            'description': "Aggregated price details from top platforms.",
            'category': "General",
            'comparison': [{'platform': p['platform'], 'price': float(p['price']), 'url': '#', 'color': '#6c5ce7'} for p in prices]
        })

    prices = PriceAggregatorService.fetch_mock_prices(product.name)
    platforms_colors = {
        'Amazon': '#ff9900',
        'Zepto': '#ff3366',
        'Blinkit': '#f7cb46'
    }
    
    comparison = []
    for p in prices:
        comparison.append({
            'platform': p['platform'],
            'price': float(p['price']),
            'url': f"/cart/add/{product.id}/",
            'color': platforms_colors.get(p['platform'], '#6c5ce7')
        })
        
    return JsonResponse({
        'name': product.name,
        'description': product.description or f"Fresh and high quality {product.name} sourced daily.",
        'category': product.category.name,
        'comparison': comparison
    })
