from django.shortcuts import render
from django.contrib.auth.decorators import user_passes_test
from aggregator.models import SearchLog, Platform
from orders.models import Order
from django.db.models import Count
import json

@user_passes_test(lambda u: u.is_staff)
def admin_dashboard(request):
    # Analytics for search logs
    top_searches = SearchLog.objects.values('query').annotate(count=Count('query')).order_by('-count')[:5]
    
    # Order statistics
    order_counts = Order.objects.values('status').annotate(count=Count('status'))
    
    # Platform availability
    platforms = Platform.objects.all()
    
    # Prepare data for charts (Chart.js)
    chart_data = {
        'labels': [s['query'] for s in top_searches],
        'counts': [s['count'] for s in top_searches]
    }
    
    context = {
        'top_searches': top_searches,
        'order_counts': order_counts,
        'platforms': platforms,
        'chart_data_json': json.dumps(chart_data)
    }
    return render(request, 'dashboard/admin_dashboard.html', context)
