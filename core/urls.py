from django.urls import path
from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('industry/add/', views.add_industry, name='industry_add'),
    path('approval/add/', views.add_approval, name='approval_add'),
    path('support/add/', views.add_support_request, name='support_add'),
    path('approval/<int:pk>/', views.approval_detail, name='approval_detail'),
    path('officer-login/', views.admin_login_view, name='admin_login'),
    path('officer-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path(
        'officer-dashboard/company/<int:pk>/',
        views.admin_company_detail,
        name='admin_company_detail',
    ),
]
