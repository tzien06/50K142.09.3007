from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='order-home'),
    path('tra-cuu/', views.listing, name='order-list'),
    path('tao/', views.form, name='order-create'),
    path('chon-san-pham/', views.picker, name='order-picker'),
    path('khach-hang/', views.customer_search, name='order-customers'),
    path('tinh-tien/', views.preview, name='order-preview'),
    path('<str:code>/', views.detail, name='order-detail'),
    path('<str:code>/sua/', views.form, name='order-edit'),
    path('<str:code>/chon-san-pham/', views.picker, name='order-edit-picker'),
    path('<str:code>/tinh-tien/', views.preview, name='order-edit-preview'),
    path('<str:code>/<str:kind>/', views.action, name='order-action'),
]
