from django.db import models
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator
import os

def email_attachment_upload_path(instance, filename):
    """Generate upload path for email attachment files"""
    return f'email_attachments/{instance.email.id}/{filename}'

class MassEmail(models.Model):
    STATUS_CHOICES = [
        ('draft', 'Draft'),
        ('queued', 'Queued'),
        ('sending', 'Sending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
    ]
    
    RECIPIENT_TYPE_CHOICES = [
        ('all', 'All Users'),
        ('active', 'Active Users Only'),
        ('pending', 'Pending Users Only'),
        ('custom', 'Custom Selection'),
    ]
    
    subject = models.CharField(max_length=200)
    content = models.TextField()
    recipient_type = models.CharField(max_length=20, choices=RECIPIENT_TYPE_CHOICES, default='all')
    custom_recipients = models.ManyToManyField(User, blank=True, related_name='custom_emails')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='draft')
    sent_by = models.ForeignKey(User, on_delete=models.CASCADE, related_name='sent_emails')
    total_recipients = models.IntegerField(default=0)
    sent_count = models.IntegerField(default=0)
    failed_count = models.IntegerField(default=0)
    scheduled_at = models.DateTimeField(null=True, blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Mass Email'
        verbose_name_plural = 'Mass Emails'
    
    def __str__(self):
        return f"{self.subject} - {self.get_status_display()}"
    
    @property
    def success_rate(self):
        if self.total_recipients > 0:
            return round((self.sent_count / self.total_recipients) * 100, 2)
        return 0
    
    @property
    def failure_rate(self):
        if self.total_recipients > 0:
            return round((self.failed_count / self.total_recipients) * 100, 2)
        return 0
    
    def get_recipients(self):
        """Get the list of recipients based on recipient_type"""
        if self.recipient_type == 'all':
            return User.objects.filter(is_active=True)
        elif self.recipient_type == 'active':
            return User.objects.filter(is_active=True, profile__status='active')
        elif self.recipient_type == 'pending':
            return User.objects.filter(is_active=True, profile__status='pending')
        elif self.recipient_type == 'custom':
            return self.custom_recipients.all()
        return User.objects.none()

class EmailAttachment(models.Model):
    email = models.ForeignKey(MassEmail, on_delete=models.CASCADE, related_name='attachments')
    file = models.FileField(
        upload_to=email_attachment_upload_path,
        validators=[FileExtensionValidator(allowed_extensions=['pdf', 'jpg', 'jpeg', 'png', 'gif', 'doc', 'docx', 'txt'])],
        help_text="Upload PDF, images, or document files. Max size: 10MB"
    )
    filename = models.CharField(max_length=255)
    file_size = models.IntegerField(default=0)
    uploaded_at = models.DateTimeField(auto_now_add=True)
    
    def __str__(self):
        return f"{self.filename} - {self.email.subject}"
    
    def save(self, *args, **kwargs):
        if self.file:
            self.filename = os.path.basename(self.file.name)
            self.file_size = self.file.size
        super().save(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        # Delete the file when the attachment is deleted
        if self.file:
            if os.path.isfile(self.file.path):
                os.remove(self.file.path)
        super().delete(*args, **kwargs)
    
    @property
    def file_size_mb(self):
        return round(self.file_size / (1024 * 1024), 2)

class EmailQueue(models.Model):
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('sent', 'Sent'),
        ('failed', 'Failed'),
        ('retrying', 'Retrying'),
    ]
    
    email = models.ForeignKey(MassEmail, on_delete=models.CASCADE, related_name='queue_items')
    recipient = models.ForeignKey(User, on_delete=models.CASCADE, related_name='email_queue')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    error_message = models.TextField(blank=True)
    retry_count = models.IntegerField(default=0)
    max_retries = models.IntegerField(default=3)
    queued_at = models.DateTimeField(auto_now_add=True)
    sent_at = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        ordering = ['-queued_at']
        unique_together = ['email', 'recipient']
    
    def __str__(self):
        return f"{self.email.subject} -> {self.recipient.username} ({self.status})"
    
    @property
    def can_retry(self):
        return self.status == 'failed' and self.retry_count < self.max_retries
