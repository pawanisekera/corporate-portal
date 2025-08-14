from django.urls import path
from . import views

urlpatterns = [
    path('', views.email_list, name='email_list'),
    path('compose/', views.compose_email, name='email_compose'),
    path('<int:email_id>/', views.email_detail, name='email_detail'),
    path('<int:email_id>/edit/', views.edit_email, name='email_edit'),
    path('<int:email_id>/delete/', views.delete_email, name='email_delete'),
    path('<int:email_id>/send/', views.send_email, name='email_send'),
    path('<int:email_id>/cancel/', views.cancel_email, name='email_cancel'),
    path('queue/', views.email_queue, name='email_queue'),
    path('queue/<int:queue_id>/retry/', views.retry_email, name='retry_email'),
    path('process/', views.process_emails, name='process_emails'),
] 