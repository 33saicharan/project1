import os
import django
from django.conf import settings
from django.template import loader

# Configure minimal Django settings
if not settings.configured:
    settings.configure(
        DEBUG=True,
        TEMPLATES=[{
            'BACKEND': 'django.template.backends.django.DjangoTemplates',
            'DIRS': [os.path.join(os.getcwd(), 'templates')],
            'APP_DIRS': True,
        }],
        INSTALLED_APPS=['aggregator', 'products', 'category'],
        BASE_DIR=os.getcwd(),
    )
    django.setup()

def test_render():
    context = {
        'product_name': 'Tomato',
        'prices': [{'platform': 'Zepto', 'price': 40.00}],
        'cheapest': {'platform': 'Zepto'},
        'product': {'image_url': 'http://test.com/img.jpg'}
    }
    try:
        rendered = loader.render_to_string('aggregator/compare.html', context)
        print("--- RENDERED OUTPUT START ---")
        # Print first 20 lines and lines containing prices
        lines = rendered.split('\n')
        for i, line in enumerate(lines):
            if i < 20 or '₹' in line or 'Tomato' in line:
                print(f"{i+1}: {line.strip()}")
        print("--- RENDERED OUTPUT END ---")
    except Exception as e:
        print(f"Error rendering: {e}")

if __name__ == "__main__":
    test_render()
