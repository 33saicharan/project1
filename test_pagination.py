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

def test_pagination_overlap(slug):
    factory = RequestFactory()
    from django.contrib.auth.models import AnonymousUser
    category = Category.objects.get(slug=slug)
    
    pages = []
    for page_num in [1, 2, 3]:
        request = factory.get(f'/category/{slug}/', {'page': page_num})
        request.user = AnonymousUser()
        # Add AJAX header
        request.headers = {'x-requested-with': 'XMLHttpRequest'}
        
        response = category_detail(request, slug=slug)
        content = response.content.decode('utf-8')
        
        # Extract product names from the rendered HTML
        import re
        # Find all <h6> containing product names
        names = re.findall(r'<h6 class="fw-bold mb-1 text-truncate" title="(.*?)">', content)
        pages.append(set(names))
        print(f"Page {page_num} products: {names}")

    # Check for overlaps
    for i in range(len(pages)):
        for j in range(i + 1, len(pages)):
            overlap = pages[i].intersection(pages[j])
            if overlap:
                print(f"!!! OVERLAP FOUND between page {i+1} and {j+1}: {overlap}")
            else:
                print(f"No overlap between page {i+1} and {j+1}")

if __name__ == "__main__":
    # Ensure a category exists
    slug = "vegetables" # Example slug
    try:
        test_pagination_overlap(slug)
    except Exception as e:
        print(f"Error: {e}")
