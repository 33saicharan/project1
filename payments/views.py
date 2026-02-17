from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from orders.models import Order
from .models import Payment
from django.contrib import messages

@login_required
def process_payment(request, order_id):
    order = get_object_or_404(Order, order_id=order_id, user=request.user)
    
    # Ensure payment exists and is pending
    payment = get_object_or_404(Payment, order=order)
    
    if payment.status == 'Success':
        return redirect('order_history')
        
    return render(request, 'payments/process.html', {
        'order': order,
        'payment': payment
    })

@login_required
def confirm_payment(request, order_id):
    order = get_object_or_404(Order, order_id=order_id, user=request.user)
    payment = get_object_or_404(Payment, order=order)
    
    if request.method == 'POST':
        # Simulate successful payment logic
        payment.status = 'Success'
        payment.save()
        
        # Update order status to Processing (since it's paid)
        order.status = 'Processing'
        order.save()
        
        # Clear cart now that payment is confirmed
        request.user.cart.items.all().delete()
        
        messages.success(request, f"Payment successful for Order {order.order_id}!")
        return render(request, 'orders/success.html', {'order': order})
        
    return redirect('process_payment', order_id=order_id)
