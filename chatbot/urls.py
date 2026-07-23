from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),

    # User
    path('complaint/', views.submit_complaint, name='submit_complaint'),
    path('complaint/result/<int:pk>/', views.complaint_result, name='complaint_result'),

    # Admin
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin-dashboard/complaint/<int:pk>/', views.complaint_detail, name='complaint_detail'),
    path('admin-dashboard/complaint/<int:pk>/status/<str:new_status>/', views.update_status, name='update_status'),
    path('admin-dashboard/complaint/<int:pk>/delete/', views.delete_complaint, name='delete_complaint'),
]
