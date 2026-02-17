import os
import django
from django.conf import settings

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'grocery_aggregator.settings')
django.setup()

print("Django setup successful.")

try:
    from aggregator.views import index, compare_product
    print("Aggregator views imported.")
except Exception as e:
    print(f"Error importing aggregator views: {e}")

try:
    from category.views import category_detail
    print("Category views imported.")
except Exception as e:
    print(f"Error importing category views: {e}")

try:
    from payments.views import process_payment, confirm_payment
    print("Payments views imported.")
except Exception as e:
    print(f"Error importing payments views: {e}")

from django.template import loader
try:
    loader.get_template('aggregator/index.html')
    loader.get_template('category/category_detail.html')
    loader.get_template('payments/process.html')
    loader.get_template('orders/success.html')
    print("Templates verified.")
except Exception as e:
    print(f"Template error: {e}")
