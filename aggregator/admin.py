from django.contrib import admin
from .models import Platform, PlatformPrice, SearchLog

@admin.register(Platform)
class PlatformAdmin(admin.ModelAdmin):
    list_display = ('name', 'is_active')

@admin.register(PlatformPrice)
class PlatformPriceAdmin(admin.ModelAdmin):
    list_display = ('product', 'platform', 'price', 'in_stock')
    list_filter = ('platform', 'product')

@admin.register(SearchLog)
class SearchLogAdmin(admin.ModelAdmin):
    list_display = ('query', 'user', 'timestamp')
