from django.urls import path
from . import views

urlpatterns = [
    path('xem/', views.stock_view, name='stock-view'),
    path('', views.overview, name='inventory-home'),
    path('tra-cuu/', views.lookup, name='inventory-lookup'),
    path('cap-nhat/', views.choose, name='inventory-choose'),
    path('cap-nhat/<str:code>/', views.update, name='inventory-update'),
]
