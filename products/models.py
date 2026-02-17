from django.db import models
from category.models import Category

class Product(models.Model):
    name = models.CharField(max_length=255, unique=True)
    slug = models.SlugField(max_length=255, unique=True, blank=True, null=True, default='')
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True, blank=True, related_name='products')
    image_url = models.URLField(max_length=500, null=True, blank=True)
    description = models.TextField(blank=True, null=True)
    unit = models.CharField(max_length=50, help_text="e.g., Kg, Packet, Dozen", default='1 kg')
    base_price = models.DecimalField(max_digits=10, decimal_places=2, help_text="Reference price", default=0.0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.name

class WishListItem(models.Model):
    user = models.ForeignKey('auth.User', on_delete=models.CASCADE, related_name='wishlist_items')
    product_name = models.CharField(max_length=255) # Stores name for virtual product support
    added_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        unique_together = ('user', 'product_name')

    def __str__(self):
        return f"{self.user.username} - {self.product_name}"
