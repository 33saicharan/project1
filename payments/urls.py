from django.urls import path
from . import views

urlpatterns = [
    path('process/<str:order_id>/', views.process_payment, name='process_payment'),
    path('confirm/<str:order_id>/', views.confirm_payment, name='confirm_payment'),
]
