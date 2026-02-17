from django.urls import path
from . import views

urlpatterns = [
    path('products/', views.product_list, name='product_list'),
    path('product/<slug:slug>/', views.product_detail, name='product_detail'),
    path('api/list/', views.api_product_list, name='api_product_list'),
    path('api/details/', views.api_product_details, name='api_product_details'),
]
