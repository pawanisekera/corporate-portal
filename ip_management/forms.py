from django import forms
from .models import BannedIP

class BannedIPForm(forms.ModelForm):
    class Meta:
        model = BannedIP
        fields = ['ip_address', 'scope', 'action_blocked', 'reason', 'is_active']
        widgets = {
            'ip_address': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'e.g., 192.168.1.100 or 192.168.1.*'
            }),
            'scope': forms.Select(attrs={'class': 'form-control'}),
            'action_blocked': forms.Select(attrs={'class': 'form-control'}),
            'reason': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 3,
                'placeholder': 'Enter the reason for banning this IP address'
            }),
            'is_active': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
    
    def clean_ip_address(self):
        ip_address = self.cleaned_data.get('ip_address')
        if ip_address:
            # Basic validation for IP address format
            parts = ip_address.split('.')
            if len(parts) != 4:
                raise forms.ValidationError('IP address must have exactly 4 parts separated by dots.')
            
            for part in parts:
                if part == '*':
                    continue
                try:
                    num = int(part)
                    if num < 0 or num > 255:
                        raise forms.ValidationError('Each IP part must be between 0 and 255.')
                except ValueError:
                    raise forms.ValidationError('IP parts must be numbers or wildcards (*).')
        
        return ip_address 