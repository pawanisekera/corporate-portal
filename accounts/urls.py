from django.urls import path
from . import views

urlpatterns = [
    # Public authentication
    path('register/', views.register, name='register'),
    path('login/', views.user_login, name='login'),
    path('logout/', views.user_logout, name='logout'),
    
    # User dashboard
    path('dashboard/', views.user_dashboard, name='user_dashboard'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('profile/change-password/', views.change_password, name='change_password'),
    path('messages/', views.view_messages, name='view_messages'),
    
    # Admin views
    path('admin/dashboard/', views.admin_dashboard, name='admin_dashboard'),
    path('admin/users/', views.user_management, name='user_management'),
    path('admin/users/<int:user_id>/approve/', views.approve_user, name='approve_user'),
    path('admin/users/<int:user_id>/reject/', views.reject_user, name='reject_user'),
    path('admin/users/<int:user_id>/suspend/', views.suspend_user, name='suspend_user'),
    path('admin/users/<int:user_id>/delete/', views.delete_user, name='delete_user'),
    path('avatar-gallery/', views.avatar_gallery, name='avatar_gallery'),
] 