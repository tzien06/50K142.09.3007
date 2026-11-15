from django.urls import path
from . import views

urlpatterns = [
    path('', views.index, name='report-filter'),
    path('ket-qua/', views.result, name='report-result'),
    path('huy/', views.cancel, name='report-cancel'),
    path('excel/', views.export, name='report-export'),
]
