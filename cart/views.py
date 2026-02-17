from django.shortcuts import render, redirect, get_object_or_404
from .models import Cart, CartItem
from products.models import Product
from django.contrib.auth.decorators import login_required

@login_required
def cart_detail(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    return render(request, 'cart/detail.html', {'cart': cart})

@login_required
def add_to_cart(request, product_id):
    product = get_object_or_404(Product, id=product_id)
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    if not created:
        cart_item.quantity += 1
        cart_item.save()
    return redirect('cart_detail')

@login_required
def update_cart(request, item_id):
    item = get_object_or_404(CartItem, id=item_id, cart__user=request.user)
    action = request.POST.get('action')
    if action == 'increase':
        item.quantity += 1
        item.save()
    elif action == 'decrease':
        if item.quantity > 1:
            item.quantity -= 1
            item.save()
        else:
            item.delete()
    elif action == 'remove':
        item.delete()
    return redirect('cart_detail')

@login_required
def clear_cart(request):
    cart, created = Cart.objects.get_or_create(user=request.user)
    cart.items.all().delete()
    return redirect('cart_detail')

@login_required
def add_to_cart_by_name(request):
    """
    Adds a product to cart by name, creating it in DB if it doesn't exist.
    Useful for 'Explore All' page where items might be mock-only initially.
    """
    product_name = request.GET.get('name')
    if not product_name:
        return redirect('product_list')

    # 1. Try to find existing product (Initial check)
    product = Product.objects.filter(name__iexact=product_name).first()

    if not product:
        # 2. If not found, create it using API data
        from aggregator.services.products_api import ProductsAPIService
        from category.models import Category
        from django.utils.text import slugify
        
        api_data = ProductsAPIService.get_product_details(product_name)
        resolved_name = api_data.get('name', product_name)
        
        # 2a. Check if the resolved name from API exists in DB (to avoid unique name clash)
        product = Product.objects.filter(name__iexact=resolved_name).first()
        
        if not product:
            # Get or Create Category
            cat_data = api_data.get('category', 'General')
            cat_name = cat_data if isinstance(cat_data, str) else cat_data.get('name', 'General')
            
            category, _ = Category.objects.get_or_create(name=cat_name)
            
            # Generate unique slug
            base_slug = slugify(resolved_name)
            slug = base_slug
            counter = 1
            while Product.objects.filter(slug=slug).exists():
                slug = f"{base_slug}-{counter}"
                counter += 1
            
            product = Product.objects.create(
                name=resolved_name,
                category=category,
                base_price=api_data.get('base_price', 100.00),
                unit=api_data.get('unit', '1 unit'),
                description=f"Fresh {resolved_name}",
                image_url=api_data.get('image_url'),
                slug=slug
            )

    # 3. Add to Cart (Reuse logic)
    cart, _ = Cart.objects.get_or_create(user=request.user)
    cart_item, created = CartItem.objects.get_or_create(cart=cart, product=product)
    
    if not created:
        cart_item.quantity += 1
        cart_item.save()
        
    return redirect('cart_detail')
