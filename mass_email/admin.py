from django.contrib import admin
from django.db import models
from .models import MassEmail, EmailAttachment, EmailQueue

class EmailAttachmentInline(admin.TabularInline):
    model = EmailAttachment
    extra = 1
    readonly_fields = ('file_size_mb',)

@admin.register(MassEmail)
class MassEmailAdmin(admin.ModelAdmin):
    list_display = ('subject', 'recipient_type', 'status', 'sent_by', 'total_recipients', 'sent_count', 'success_rate', 'created_at')
    list_filter = ('status', 'recipient_type', 'created_at')
    search_fields = ('subject', 'content', 'sent_by__username')
    readonly_fields = ('total_recipients', 'sent_count', 'failed_count', 'success_rate', 'failure_rate', 'created_at', 'updated_at')
    ordering = ('-created_at',)
    inlines = [EmailAttachmentInline]
    
    fieldsets = (
        ('Email Content', {
            'fields': ('subject', 'content')
        }),
        ('Recipients', {
            'fields': ('recipient_type', 'custom_recipients')
        }),
        ('Status & Statistics', {
            'fields': ('status', 'total_recipients', 'sent_count', 'failed_count', 'success_rate', 'failure_rate')
        }),
        ('Scheduling', {
            'fields': ('scheduled_at', 'sent_at')
        }),
        ('Sender', {
            'fields': ('sent_by',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['queue_emails', 'cancel_emails']
    
    def queue_emails(self, request, queryset):
        updated = queryset.update(status='queued')
        self.message_user(request, f'{updated} emails were queued for sending.')
    queue_emails.short_description = "Queue selected emails for sending"
    
    def cancel_emails(self, request, queryset):
        updated = queryset.filter(status__in=['draft', 'queued']).update(status='draft')
        self.message_user(request, f'{updated} emails were cancelled.')
    cancel_emails.short_description = "Cancel selected emails"
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('sent_by')
    
    def save_model(self, request, obj, form, change):
        if not change:  # Only set sent_by on creation
            obj.sent_by = request.user
        super().save_model(request, obj, form, change)

@admin.register(EmailAttachment)
class EmailAttachmentAdmin(admin.ModelAdmin):
    list_display = ('filename', 'email_subject', 'file_size_mb', 'uploaded_at')
    list_filter = ('uploaded_at',)
    search_fields = ('filename', 'email__subject')
    readonly_fields = ('file_size_mb', 'uploaded_at')
    ordering = ('-uploaded_at',)
    
    def email_subject(self, obj):
        return obj.email.subject
    email_subject.short_description = 'Email Subject'
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('email')

@admin.register(EmailQueue)
class EmailQueueAdmin(admin.ModelAdmin):
    list_display = ('email_subject', 'recipient', 'status', 'retry_count', 'queued_at', 'sent_at')
    list_filter = ('status', 'queued_at', 'sent_at')
    search_fields = ('email__subject', 'recipient__username', 'recipient__email')
    readonly_fields = ('queued_at', 'sent_at')
    ordering = ('-queued_at',)
    
    fieldsets = (
        ('Email Details', {
            'fields': ('email', 'recipient')
        }),
        ('Status', {
            'fields': ('status', 'error_message')
        }),
        ('Retry Information', {
            'fields': ('retry_count', 'max_retries')
        }),
        ('Timestamps', {
            'fields': ('queued_at', 'sent_at')
        }),
    )
    
    actions = ['retry_failed_emails', 'reset_retry_count']
    
    def retry_failed_emails(self, request, queryset):
        failed_emails = queryset.filter(status='failed', retry_count__lt=models.F('max_retries'))
        updated = failed_emails.update(status='retrying', retry_count=models.F('retry_count') + 1)
        self.message_user(request, f'{updated} failed emails were queued for retry.')
    retry_failed_emails.short_description = "Retry failed emails"
    
    def reset_retry_count(self, request, queryset):
        updated = queryset.update(retry_count=0)
        self.message_user(request, f'{updated} emails had their retry count reset.')
    reset_retry_count.short_description = "Reset retry count"
    
    def email_subject(self, obj):
        return obj.email.subject
    email_subject.short_description = 'Email Subject'
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('email', 'recipient')
