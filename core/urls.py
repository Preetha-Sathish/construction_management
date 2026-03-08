from django.urls import path
from django.contrib.auth import views as auth_views
from . import views

urlpatterns = [
    # Public pages
    path('', views.home, name='home'),
    path('about/', views.about, name='about'),
    path('services/', views.services, name='services'),
    path('projects/', views.public_projects, name='public_projects'),
    path('contact/', views.contact, name='contact'),
    
    # Authentication
    path('login/', views.CustomLoginView.as_view(), name='login'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboard - Main redirect
    path('dashboard/', views.dashboard, name='dashboard'),
    
    # Admin Dashboard URLs
    path('dashboard/admin/', views.admin_dashboard, name='admin_dashboard'),
    path('dashboard/admin/clients/', views.admin_clients, name='admin_clients'),
    path('dashboard/admin/clients/add/', views.admin_add_client, name='admin_add_client'),
    path('dashboard/admin/clients/<int:user_id>/edit/', views.admin_edit_client, name='admin_edit_client'),
    path('dashboard/admin/clients/<int:user_id>/delete/', views.admin_delete_client, name='admin_delete_client'),
    
    # Admin Projects URLs
    path('dashboard/admin/projects/', views.admin_projects, name='admin_projects'),
    path('dashboard/admin/projects/add/', views.admin_add_project, name='admin_add_project'),
    path('dashboard/admin/projects/<int:project_id>/edit/', views.admin_edit_project, name='admin_edit_project'),
    path('dashboard/admin/projects/<int:project_id>/delete/', views.admin_delete_project, name='admin_delete_project'),
    path('dashboard/admin/projects/<int:project_id>/update-progress/', views.admin_update_progress, name='admin_update_progress'),
    path('dashboard/admin/projects/<int:project_id>/upload-image/', views.admin_upload_image, name='admin_upload_image'),
    
    # Admin Quotations URLs
    path('dashboard/admin/quotations/', views.admin_quotations, name='admin_quotations'),
    path('dashboard/admin/quotations/<int:quotation_id>/', views.admin_quotation_detail, name='admin_quotation_detail'),
    path('dashboard/admin/quotations/<int:quotation_id>/review/', views.admin_review_quotation, name='admin_review_quotation'),
    
    # Admin Inquiries URLs
    path('dashboard/admin/inquiries/', views.admin_inquiries, name='admin_inquiries'),
    path('dashboard/admin/inquiries/<int:inquiry_id>/', views.admin_inquiry_detail, name='admin_inquiry_detail'),
    path('dashboard/admin/inquiries/<int:inquiry_id>/update/', views.admin_update_inquiry_status, name='admin_update_inquiry_status'),
    
    # Client Dashboard URLs
    path('dashboard/client/', views.client_dashboard, name='client_dashboard'),
    path('dashboard/client/projects/', views.client_projects, name='client_projects'),
    path('dashboard/client/projects/<int:project_id>/', views.client_project_detail, name='client_project_detail'),
    path('dashboard/client/quotations/', views.client_quotations, name='client_quotations'),
    path('dashboard/client/quotations/request/', views.client_request_quotation, name='client_request_quotation'),
    path('dashboard/client/quotations/<int:quotation_id>/', views.client_quotation_detail, name='client_quotation_detail'),
    
    # Engineer Dashboard URLs
    path('dashboard/engineer/', views.engineer_dashboard, name='engineer_dashboard'),
    path('dashboard/engineer/projects/', views.engineer_projects, name='engineer_projects'),
    path('dashboard/engineer/projects/<int:project_id>/', views.engineer_project_detail, name='engineer_project_detail'),
    path('dashboard/engineer/projects/<int:project_id>/update/', views.engineer_update_project, name='engineer_update_project'),
    
    # Profile
    path('dashboard/profile/', views.profile, name='profile'),
]