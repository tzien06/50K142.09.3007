from django.urls import path
from . import views

urlpatterns = [
    path("", views.customer_list, name="customer-list"),
    path("them/", views.customer_add, name="customer-add"),
    path("huy/", views.customer_cancel, name="customer-cancel"),
    path("<str:code>/", views.customer_detail, name="customer-detail"),
    path("<str:code>/sua/", views.customer_edit, name="customer-edit"),
    path("<str:code>/phan-loai/", views.customer_group, name="customer-group"),
]
