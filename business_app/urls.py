from django.urls import path
from business_app import views

urlpatterns = [
    path('products/', views.ProductListView.as_view(), name='products'),
    path('products/<int:pk>/', views.ProductDetailView.as_view(), name='product-detail'),
    path('orders/', views.OrderListView.as_view(), name='orders'),
    path('shops/', views.ShopListView.as_view(), name='shops'),
]
