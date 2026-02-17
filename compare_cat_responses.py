import os
import sys
import django
from django.test import RequestFactory

# Setup Django environment
sys.path.append(os.getcwd())
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'grocery_aggregator.settings')
django.setup()

from category.views import category_detail
from category.models import Category

def compare_responses(slug):
    factory = RequestFactory()
    category = Category.objects.get(slug=slug)
    from django.contrib.auth.models import AnonymousUser

    # 1. Standard Request (Initial Load)
    req_std = factory.get(f'/category/category/{slug}/')
    req_std.user = AnonymousUser()
    resp_std = category_detail(req_std, slug=slug)
    content_std = resp_std.content.decode('utf-8')
    
    # 2. AJAX Request (Page 1)
    req_ajax = factory.get(f'/category/category/{slug}/', {'page': 1})
    req_ajax.user = AnonymousUser()
    req_ajax.headers = {'x-requested-with': 'XMLHttpRequest'}
    resp_ajax = category_detail(req_ajax, slug=slug)
    content_ajax = resp_ajax.content.decode('utf-8')

    print(f"--- STANDARD RESPONSE (first 500 chars) ---")
    print(content_std[:500])
    print(f"--- AJAX RESPONSE (first 500 chars) ---")
    print(content_ajax[:500])

    # Check for brand 'Generic' in both
    print(f"Generic badge in Standard: {'Generic' in content_std}")
    print(f"Generic badge in AJAX: {'Generic' in content_ajax}")

if __name__ == "__main__":
    compare_responses("fruits")
