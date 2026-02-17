from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from .models import Order, OrderItem, PlatformOrderMapping
from cart.models import Cart
from aggregator.services import OrderRoutingService
from aggregator.models import Platform
from payments.models import Payment
import uuid

@login_required
def checkout(request):
    cart = request.user.cart
    if cart.items.count() == 0:
        return redirect('cart_detail')
    
    # 1. Determine cheapest platform for this cart
    cheapest_name, total_price = OrderRoutingService.get_cheapest_platform(cart.items.all())
    platform = Platform.objects.get_or_create(name=cheapest_name)[0]
    
    if request.method == 'POST':
        # 2. Extract address and payment method
        address = request.POST.get('address', 'Default Address')
        payment_method = request.POST.get('payment_method', 'Cash on Delivery')
        
        # 3. Create Order
        order = Order.objects.create(
            user=request.user,
            total_amount=total_price,
            status='Processing',
            platform_assigned=platform,
            address=address
        )
        
        # 4. Create Order Items
        for item in cart.items.all():
            OrderItem.objects.create(
                order=order,
                product=item.product,
                quantity=item.quantity,
                price_at_order=item.product.base_price # Simplified
            )
        
        # 5. Create Payment record
        payment = Payment.objects.create(
            order=order,
            method=payment_method,
            status='Pending',
            amount=total_price,
            transaction_id=f"TXN-{uuid.uuid4().hex[:12].upper()}"
        )
        
        # 6. Route to Platform (Simulation)
        PlatformOrderMapping.objects.create(
            order=order,
            platform=platform,
            external_order_id=f"EXT-{uuid.uuid4().hex[:8].upper()}"
        )
        
        if payment_method == 'Cash on Delivery':
            # 7. Clear Cart (only for COD or after payment)
            cart.items.all().delete()
            return render(request, 'orders/success.html', {'order': order})
        else:
            # Redirect to payment processing for Google Pay / Credit Card
            return redirect('process_payment', order_id=order.order_id)
        
    return render(request, 'orders/checkout.html', {
        'cart': cart,
        'cheapest_platform': platform,
        'estimated_total': total_price
    })

@login_required
def order_history(request):
    orders = request.user.orders.all().order_by('-created_at')
    return render(request, 'orders/history.html', {'orders': orders})
