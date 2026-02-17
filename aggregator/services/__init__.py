import random
from decimal import Decimal

class PriceAggregatorService:
    @staticmethod
    def fetch_mock_prices(product_name):
        """
        Simulates fetching prices from multiple platforms using Brand+Platform mapping.
        """
        from .products_api import ProductsAPIService
        return ProductsAPIService.get_platforms_with_prices(product_name)

class OrderRoutingService:
    @staticmethod
    def get_cheapest_platform(cart_items):
        """
        Determines the platform that offers the lowest total price for the given cart.
        """
        from .products_api import ProductsAPIService
        platforms = ProductsAPIService.PLATFORM_METADATA.keys()
        platform_totals = {p: Decimal('0.0') for p in platforms}
        
        for item in cart_items:
            prices = PriceAggregatorService.fetch_mock_prices(item.product.name)
            for p_data in prices:
                platform_totals[p_data['platform']] += p_data['price'] * item.quantity
        
        # Find platform with minimum total
        cheapest_platform = min(platform_totals, key=platform_totals.get)
        return cheapest_platform, platform_totals[cheapest_platform]
