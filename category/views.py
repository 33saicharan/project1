from django.shortcuts import render, get_object_or_404
from .models import Category
from products.models import Product, WishListItem
from aggregator.services.products_api import ProductsAPIService

def category_detail(request, slug):
    category = get_object_or_404(Category, slug=slug)
    query = request.GET.get('q', '')
    brand_filter = request.GET.get('brand', '')
    
    # 1. Fetch products from service (which includes Brand mapping)
    all_products = ProductsAPIService.get_products_by_category(category.name)
    
    # 2. Extract unique brands for filter chips
    brands = sorted(list(set(p['brand'] for p in all_products if p['brand'] != 'Generic')))
    
    # 3. Apply Search and Brand Filters
    filtered_products = all_products
    if query:
        filtered_products = [p for p in filtered_products if query.lower() in p['name'].lower()]
    if brand_filter:
        filtered_products = [p for p in filtered_products if p['brand'] == brand_filter]

    # 4. Custom Pagination for AJAX "Show More"
    items_per_page = 8
    
    # Sort products for consistency across pages (Stability: brand then name)
    filtered_products.sort(key=lambda x: (x.get('brand', ''), x.get('name', '')))
    
    page = int(request.GET.get('page', 1))
    start = (page - 1) * items_per_page
    end = start + items_per_page
    
    products = filtered_products[start:end]
    has_more = end < len(filtered_products)
    next_page = page + 1 if has_more else None
    
    wishlisted_products = []
    if request.user.is_authenticated:
        wishlisted_products = list(WishListItem.objects.filter(user=request.user).values_list('product_name', flat=True))

    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return render(request, 'category/product_list_partial.html', {
            'products': products,
            'has_more': has_more,
            'next_page': next_page,
            'wishlisted_products': wishlisted_products
        })
        
    return render(request, 'category/category_detail.html', {
        'category': category,
        'products': products,
        'brands': brands,
        'has_more': has_more,
        'next_page': next_page,
        'total_count': len(filtered_products),
        'query': query,
        'current_brand': brand_filter,
        'wishlisted_products': wishlisted_products
    })
