import os
import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'grocery_aggregator.settings')
django.setup()

from django.template import loader

templates = [
    'aggregator/index.html',
    'category/category_detail.html',
    'payments/process.html',
    'orders/success.html',
    'base.html'
]

for t in templates:
    try:
        loader.get_template(t)
        print(f"Verified: {t}")
    except Exception as e:
        print(f"Error in {t}: {e}")
