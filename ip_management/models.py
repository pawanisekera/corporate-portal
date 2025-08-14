from django.db import models
from django.contrib.auth.models import User
from django.core.validators import RegexValidator
import ipaddress

# Create your models here.

class BannedIP(models.Model):
    SCOPE_CHOICES = [
        ('site', 'Site-specific'),
        ('global', 'Global'),
    ]
    
    ACTION_CHOICES = [
        ('login', 'Login Only'),
        ('registration', 'Registration Only'),
        ('full_site', 'Full Site'),
        ('all', 'All Actions'),
    ]
    
    ip_address = models.CharField(
        max_length=45,
        validators=[
            RegexValidator(
                regex=r'^(\d{1,3}\.){3}\d{1,3}(\/\d{1,2})?$|^(\d{1,3}\.){3}\*$|^(\d{1,3}\.){2}\*$|^(\d{1,3}\.)\*$|^\*$',
                message='Enter a valid IP address or wildcard pattern (e.g., 192.168.1.*, 192.168.*, 192.*, *)'
            )
        ],
        help_text="Enter IP address or wildcard pattern (e.g., 192.168.1.*)"
    )
    scope = models.CharField(max_length=10, choices=SCOPE_CHOICES, default='site')
    action_blocked = models.CharField(max_length=20, choices=ACTION_CHOICES, default='all')
    reason = models.TextField(max_length=500)
    banned_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    
    class Meta:
        ordering = ['-created_at']
        verbose_name = 'Banned IP'
        verbose_name_plural = 'Banned IPs'
    
    def __str__(self):
        return f"{self.ip_address} ({self.get_action_blocked_display()})"
    
    def matches_ip(self, ip_to_check):
        """Check if the given IP matches this banned IP pattern"""
        try:
            # Handle wildcard patterns
            if '*' in self.ip_address:
                pattern_parts = self.ip_address.split('.')
                check_parts = ip_to_check.split('.')
                
                # Ensure we have the same number of parts
                if len(pattern_parts) != len(check_parts):
                    return False
                
                # Check each part
                for pattern_part, check_part in zip(pattern_parts, check_parts):
                    if pattern_part != '*' and pattern_part != check_part:
                        return False
                return True
            else:
                # Handle CIDR notation
                if '/' in self.ip_address:
                    banned_network = ipaddress.ip_network(self.ip_address, strict=False)
                    check_ip = ipaddress.ip_address(ip_to_check)
                    return check_ip in banned_network
                else:
                    # Exact match
                    return self.ip_address == ip_to_check
        except Exception:
            return False
    
    @property
    def display_ip(self):
        """Return a user-friendly display of the IP pattern"""
        if '*' in self.ip_address:
            return f"{self.ip_address} (Wildcard)"
        elif '/' in self.ip_address:
            return f"{self.ip_address} (CIDR)"
        else:
            return self.ip_address
    
    @property
    def is_wildcard(self):
        """Check if this is a wildcard pattern"""
        return '*' in self.ip_address
    
    @property
    def is_cidr(self):
        """Check if this is a CIDR notation"""
        return '/' in self.ip_address
