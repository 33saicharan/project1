from django.db import models
from django.contrib.auth.models import User
from products.models import Product
from aggregator.models import Platform

class Order(models.Model):
    STATUS_CHOICES = (
        ('Pending', 'Pending'),
        ('Processing', 'Processing'),
        ('Shipped', 'Shipped'),
        ('Delivered', 'Delivered'),
        ('Cancelled', 'Cancelled'),
    )

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='orders')
    total_amount = models.DecimalField(max_digits=10, decimal_places=2)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='Pending')
    platform_assigned = models.ForeignKey(Platform, on_delete=models.SET_NULL, null=True, blank=True)
    order_id = models.CharField(max_length=100, unique=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    address = models.TextField()

    def __str__(self):
        return f"Order {self.order_id} - {self.status}"

    def save(self, *args, **kwargs):
        if not self.order_id:
            import uuid
            self.order_id = f"ORD-{uuid.uuid4().hex[:10].upper()}"
        super().save(*args, **kwargs)

class OrderItem(models.Model):
    order = models.ForeignKey(Order, on_delete=models.CASCADE, related_name='items')
    product = models.ForeignKey(Product, on_delete=models.CASCADE)
    quantity = models.PositiveIntegerField()
    price_at_order = models.DecimalField(max_digits=10, decimal_places=2)

    def __str__(self):
        return f"{self.quantity} x {self.product.name} in {self.order.order_id}"

class PlatformOrderMapping(models.Model):
    order = models.OneToOneField(Order, on_delete=models.CASCADE)
    external_order_id = models.CharField(max_length=100, blank=True, null=True)
    platform = models.ForeignKey(Platform, on_delete=models.CASCADE)
    routing_status = models.CharField(max_length=50, default='Success')

    def __str__(self):
        return f"Routing for {self.order.order_id} to {self.platform.name}"
