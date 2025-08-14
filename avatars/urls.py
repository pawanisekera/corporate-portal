from django.urls import path
from . import views

urlpatterns = [
    path('', views.avatar_list, name='avatar_list'),
    path('upload/', views.upload_avatar, name='avatar_upload'),
    path('<int:avatar_id>/', views.avatar_detail, name='avatar_detail'),
    path('<int:avatar_id>/edit/', views.edit_avatar, name='avatar_edit'),
    path('<int:avatar_id>/delete/', views.delete_avatar, name='avatar_delete'),

] 