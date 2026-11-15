from django.urls import path
from . import management_views as views

urlpatterns = [
    path("", views.employee_list, name="employee-list"),
    path("them/", views.employee_add, name="employee-add"),
    path("xoa/", views.employee_delete, name="employee-delete"),
    path("huy/", views.employee_cancel, name="employee-cancel"),
]
