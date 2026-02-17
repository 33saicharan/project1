from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import Platform, PlatformPrice, SearchLog
from products.models import Product, WishListItem
from category.models import Category
from .services import PriceAggregatorService
from .services.products_api import ProductsAPIService

def index(request):
    query = request.GET.get('q', '')
    results = []
    cheapest = None
    categories = Category.objects.all()
    
    if query:
        # Log search
        SearchLog.objects.create(
            user=request.user if request.user.is_authenticated else None,
            query=query
        )
        
        # 1. Try to get DB product
        product = Product.objects.filter(name__iexact=query).first()
        
        # 2. Get API details (Exact visual mapping)
        api_data = ProductsAPIService.get_product_details(query)
        
        if product:
            # Enrich existing DB product with high-accuracy image
            category_name = product.category.name if hasattr(product, 'category') else "grocery"
            product.image_url = ProductsAPIService.fetch_image(product.name, category_name)
            product.save()
        else:
            # Create a "Virtual Product" for the template
            product = {
                'name': query,
                'image_url': ProductsAPIService.fetch_image(query, "grocery")
            }

        results = PriceAggregatorService.fetch_mock_prices(query)
        if results:
            cheapest = results[0]
            
    # 2. Get Recently Viewed (from session)
    recent_names = request.session.get('recently_viewed', [])
    recently_viewed_products = []
    for name in recent_names:
        recently_viewed_products.append({
            'name': name,
            'image_url': ProductsAPIService.fetch_image(name, "grocery")
        })

    return render(request, 'aggregator/index.html', {
        'query': query,
        'product': product if query and results else None,
        'results': results,
        'cheapest': cheapest,
        'categories': categories,
        'recently_viewed': recently_viewed_products
    })

def compare_product(request):
    product_name = request.GET.get('product', '')
    if not product_name:
        return redirect('home')
        
    # 1. Try to get real DB product (Required for Cart/ID logic)
    product = Product.objects.filter(name__iexact=product_name).first()
    
    # 2. Get high-accuracy API visualization
    api_data = ProductsAPIService.get_product_details(product_name)
    
    # 3. Handle data enrichment or virtual product creation
    display_product = None
    if product:
        # Use DB object but update image from new fetcher
        category_name = product.category.name if hasattr(product, 'category') else "grocery"
        product.image_url = ProductsAPIService.fetch_image(product.name, category_name)
        product.save()
        display_product = product
    else:
        # Create virtual dict for products not in our local DB
        display_product = {
            'name': product_name,
            'image_url': ProductsAPIService.fetch_image(product_name, "grocery")
        }

    # 4. Get real-time comparison prices
    prices = PriceAggregatorService.fetch_mock_prices(product_name)
    cheapest = prices[0] if prices else None
    
    # 5. Recently Viewed Logic (Session based)
    recently_viewed = request.session.get('recently_viewed', [])
    if product_name in recently_viewed:
        recently_viewed.remove(product_name)
    recently_viewed.insert(0, product_name)
    request.session['recently_viewed'] = recently_viewed[:6] # Keep last 6
    
    from django.template import loader
    from django.http import HttpResponse
    
    context = {
        'product_name': product_name,
        'product': display_product,
        'prices': prices,
        'cheapest': cheapest,
        'is_wishlisted': request.user.is_authenticated and WishListItem.objects.filter(user=request.user, product_name=product_name).exists()
    }
    
    template = loader.get_template('aggregator/compare.html')
    return HttpResponse(template.render(context, request))

@login_required
def toggle_wishlist(request, product_name):
    product_name = product_name.strip()
    item, created = WishListItem.objects.get_or_create(user=request.user, product_name=product_name)
    if not created:
        item.delete()
        status = 'removed'
    else:
        status = 'added'
    
    if request.headers.get('x-requested-with') == 'XMLHttpRequest':
        return JsonResponse({'status': status})
    return redirect(request.META.get('HTTP_REFERER', 'home'))

def api_search_suggestions(request):
    query = request.GET.get('q', '')
    # Mock suggestions
    suggestions = ["Milk", "Bread", "Eggs", "Apple", "Rice", "Potato", "Tomato"]
    filtered = [s for s in suggestions if query.lower() in s.lower()]
    return JsonResponse({'suggestions': filtered})

def clear_history(request):
    """Clears the recently viewed products from session."""
    if 'recently_viewed' in request.session:
        del request.session['recently_viewed']
    return redirect('home')

@login_required
def wishlist_view(request):
    """
    Displays the user's wishlist.
    Fetches product details for each item since we only store names.
    """
    wishlist_items = WishListItem.objects.filter(user=request.user).order_by('-added_at')
    products = []
    
    for item in wishlist_items:
        p_name = item.product_name.strip()
        # Enrich with full product details (image, price, etc.)
        details = ProductsAPIService.get_product_details(p_name)
        # Ensure we have a consistent object structure for the template
        product_obj = {
            'name': details.get('name', item.product_name),
            'image_url': details.get('image_url', ProductsAPIService.DEFAULT_IMAGE),
            'base_price': details.get('base_price', '0.00'),
            'unit': details.get('unit', '1 unit'),
            'brand': details.get('brand', 'Generic'),
            'id': None # Mock products don't have IDs
        }
        
        # Check if real product exists to get ID for standard add-to-cart
        real_product = Product.objects.filter(name__iexact=item.product_name).first()
        if real_product:
            product_obj['id'] = real_product.id
            
        products.append(product_obj)
        
    return render(request, 'aggregator/wishlist.html', {'products': products})
