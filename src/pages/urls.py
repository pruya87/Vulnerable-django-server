# myapp/urls.py

from django.urls import path
from . import unsafe_views, safe_views, views
from django.shortcuts import redirect

urlpatterns = [
    # Unsafe endpoint (for demonstration only) -- attackers could exploit this
    path("login_unsafe/", unsafe_views.login_view, name="login_unsafe"),
    path("register_unsafe/", unsafe_views.register, name="register_unsafe"),
    path("profile_unsafe/<int:user_id>/", unsafe_views.profile_view, name="profile_unsafe"),
    path("admin-dashboard_unsafe/", unsafe_views.admin_dashboard, name="admin-dashboard_unsafe"),
    path('dump-db-safe/', safe_views.dump_db, name='dump_db_safe'),

   
    # Safe endpoint - use this in real setups
    path("login_safe/", safe_views.login_view, name="login_safe"),
    path("register_safe/", safe_views.register, name="register_safe"),
    path("profile_safe/<int:user_id>/", safe_views.profile_view, name="profile_safe"),
    path("admin-dashboard_safe/", safe_views.admin_dashboard, name="admin-dashboard_safe"),
    path('dump-db-unsafe/', unsafe_views.dump_db, name='dump_db_unsafe'),
    
    # Common to both
    path("logout/", views.logout_view, name="logout"),
    path("", views.index_view, name="index"),
    path('trigger-error/', views.error_view, name='trigger-error'),
    path('login/', lambda request: redirect(f"/login_{request.session.get('mode', 'safe')}/"), name='login'),
    path("switch-mode/<str:mode>/", views.switch_mode, name="switch_mode"),
    ]

