from django.db import models
from django.contrib.auth.models import User
from django.core.validators import FileExtensionValidator
from django.conf import settings
import os

def avatar_upload_path(instance, filename):
    """Generate upload path for avatar files"""
    if instance.avatar_type == 'custom':
        return f'avatars/custom/{instance.uploaded_by.username}/{filename}'
    return f'avatars/shared/{filename}'

class Avatar(models.Model):
    AVATAR_TYPE_CHOICES = [
        ('custom', 'Custom'),
        ('shared', 'Shared'),
    ]
    
    AVATAR_CATEGORY_CHOICES = [
        ('general', 'General'),
        ('male', 'Male'),
        ('female', 'Female'),
        ('group', 'Group'),
    ]
    
    name = models.CharField(max_length=100)
    image = models.ImageField(
        upload_to=avatar_upload_path,
        validators=[FileExtensionValidator(allowed_extensions=['jpg', 'jpeg', 'png', 'gif'])],
        help_text="Upload JPG, PNG, or GIF files only. Max size: 5MB"
    )
    avatar_type = models.CharField(max_length=10, choices=AVATAR_TYPE_CHOICES, default='shared')
    category = models.CharField(max_length=10, choices=AVATAR_CATEGORY_CHOICES, default='general')
    uploaded_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    is_default = models.BooleanField(default=False)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
    
    def __str__(self):
        return f"{self.name} ({self.get_avatar_type_display()})"
    
    def save(self, *args, **kwargs):
        # If this avatar is being set as default, unset other defaults in the same category
        if self.is_default:
            Avatar.objects.filter(
                category=self.category,
                is_default=True,
                avatar_type='shared'
            ).exclude(pk=self.pk).update(is_default=False)
        super().save(*args, **kwargs)
    
    def delete(self, *args, **kwargs):
        # Delete the image file when the avatar is deleted
        if self.image:
            if os.path.isfile(self.image.path):
                os.remove(self.image.path)
        super().delete(*args, **kwargs)
    
    @property
    def image_url(self):
        if self.image:
            return self.image.url
        return None
    
    @property
    def file_size(self):
        if self.image and hasattr(self.image, 'size'):
            return self.image.size
        return 0
    
    @property
    def file_size_mb(self):
        return round(self.file_size / (1024 * 1024), 2)
