from django import forms
from django.contrib.auth.models import User
from .models import MassEmail, EmailAttachment

class MassEmailForm(forms.ModelForm):
    class Meta:
        model = MassEmail
        fields = ['subject', 'content', 'recipient_type', 'custom_recipients', 'scheduled_at']
        widgets = {
            'subject': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter email subject'
            }),
            'content': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 10,
                'placeholder': 'Enter email content'
            }),
            'recipient_type': forms.Select(attrs={'class': 'form-control'}),
            'custom_recipients': forms.SelectMultiple(attrs={
                'class': 'form-control',
                'size': 8,
                'style': 'min-height: 200px;'
            }),
            'scheduled_at': forms.DateTimeInput(attrs={
                'class': 'form-control',
                'type': 'datetime-local'
            }),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show active users for custom recipients
        active_users = User.objects.filter(is_active=True).order_by('username')
        self.fields['custom_recipients'].queryset = active_users
        self.fields['custom_recipients'].required = False
        self.fields['custom_recipients'].label = "Select Recipients (Hold Ctrl/Cmd to select multiple)"
        self.fields['custom_recipients'].help_text = "Choose specific users to send this email to. Hold Ctrl (Windows) or Cmd (Mac) to select multiple users."
        
        # Add better choices for recipient type
        self.fields['recipient_type'].choices = [
            ('all', 'All Users'),
            ('active', 'Active Users Only'),
            ('pending', 'Pending Users Only'),
            ('custom', 'Custom Selection'),
        ]

class EmailAttachmentForm(forms.ModelForm):
    class Meta:
        model = EmailAttachment
        fields = ['file']
        widgets = {
            'file': forms.FileInput(attrs={
                'class': 'form-control',
                'accept': '.pdf,.jpg,.jpeg,.png,.gif,.doc,.docx,.txt'
            }),
        }
    
    def clean_file(self):
        file = self.cleaned_data.get('file')
        if file:
            # Check file size (10MB limit)
            if file.size > 10 * 1024 * 1024:
                raise forms.ValidationError('File size must be under 10MB.')
            
            # Check file extension
            allowed_extensions = ['pdf', 'jpg', 'jpeg', 'png', 'gif', 'doc', 'docx', 'txt']
            file_extension = file.name.split('.')[-1].lower()
            if file_extension not in allowed_extensions:
                raise forms.ValidationError('Only PDF, images, and document files are allowed.')
        
        return file 