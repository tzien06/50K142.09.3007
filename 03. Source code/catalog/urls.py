from django.urls import path
from . import views

urlpatterns = [
    path("", views.product_list, name="product-list"),
    path("them/", views.product_add, name="product-add"),
    path('cap-ma/', views.product_code, name='product-code'),
    path("<str:code>/", views.product_detail, name="product-detail"),
    path("<str:code>/sua/", views.product_edit, name="product-edit"),
    path("<str:code>/xoa/", views.product_delete, name="product-delete"),
]
