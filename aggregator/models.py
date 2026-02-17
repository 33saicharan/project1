from django.db import models
from products.models import Product
from django.contrib.auth.models import User

class Platform(models.Model):
    name = models.CharField(max_length=100, unique=True)
    logo = models.ImageField(upload_to='platforms/', blank=True, null=True)
    is_active = models.BooleanField(default=True)

    def __str__(self):
        return self.name

class PlatformPrice(models.Model):
    product = models.ForeignKey(Product, on_delete=models.CASCADE, related_name='platform_prices')
    platform = models.ForeignKey(Platform, on_delete=models.CASCADE)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    last_updated = models.DateTimeField(auto_now=True)
    in_stock = models.BooleanField(default=True)

    class Meta:
        unique_together = ('product', 'platform')
        ordering = ['price']

    def __str__(self):
        return f"{self.product.name} @ {self.platform.name}: {self.price}"

class SearchLog(models.Model):
    user = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    query = models.CharField(max_length=255)
    timestamp = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.query} by {self.user.username if self.user else 'Guest'} at {self.timestamp}"
