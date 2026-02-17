import os
import sys
import django
from django.test import RequestFactory

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'grocery_aggregator.settings')
django.setup()

from django.conf import settings
if 'testserver' not in settings.ALLOWED_HOSTS:
    settings.ALLOWED_HOSTS.append('testserver')

from category.views import category_detail
from category.models import Category

def inspect_context(slug):
    factory = RequestFactory()
    category = Category.objects.get(slug=slug)
    from django.contrib.auth.models import AnonymousUser

    req = factory.get(f'/category/category/{slug}/')
    req.user = AnonymousUser()
    
    # We need to capture the context. Django's test client does this.
    from django.test import Client
    client = Client()
    response = client.get(f'/category/category/{slug}/')
    
    products = response.context['products']
    print(f"Total products in context: {len(products)}")
    for i, p in enumerate(products):
        # Handle both dict and model object if mixed
        name = p.name if hasattr(p, 'name') else p.get('name')
        brand = p.brand if hasattr(p, 'brand') else p.get('brand')
        is_model = hasattr(p, '_state')
        print(f"{i+1}: {name} (Brand: {brand}, Model: {is_model})")

if __name__ == "__main__":
    inspect_context("fruits")
