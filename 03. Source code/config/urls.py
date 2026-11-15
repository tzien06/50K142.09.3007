from django.urls import path, include
from accounts import views as auth_views
from core import views

urlpatterns = [
    path("bao-cao/", include("reports.urls")),
    path("don-hang/", include("orders.urls")),
    path("ton-kho/", include("inventory.urls")),
    path("khach-hang/", include("customers.urls")),
    path("tai-khoan/", include("accounts.urls")),
    path("san-pham/", include("catalog.urls")),
    path("", views.home, name="home"),
    path("dang-nhap/", auth_views.login_view, name="login"),
    path("dang-xuat/", auth_views.logout_view, name="logout"),
    path("nhap/<slug:form_key>/", views.draft_view, name="draft"),
    path("chuc-nang/<slug:key>/", views.feature, name="feature"),
]
handler403 = "core.views.forbidden"
