from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='home'),
    path('compare/', views.compare_product, name='compare_product'),
    path('wishlist/toggle/<str:product_name>/', views.toggle_wishlist, name='toggle_wishlist'),
    path('api/search/suggestions/', views.api_search_suggestions, name='api_search_suggestions'),
    path('history/clear/', views.clear_history, name='clear_history'),
    path('wishlist/', views.wishlist_view, name='wishlist_view'),
]
