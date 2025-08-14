from django.urls import path
from . import views

urlpatterns = [
    path('', views.banned_ip_list, name='banned_ip_list'),
    path('add/', views.add_banned_ip, name='banned_ip_add'),
    path('<int:ban_id>/edit/', views.edit_banned_ip, name='banned_ip_edit'),
    path('<int:ban_id>/delete/', views.delete_banned_ip, name='banned_ip_delete'),
    path('<int:ban_id>/toggle/', views.toggle_banned_ip, name='banned_ip_toggle'),
] 