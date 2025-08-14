from django import forms
from django.contrib.auth.forms import UserCreationForm, AuthenticationForm, PasswordChangeForm
from django.contrib.auth.models import User
from .models import UserProfile
from avatars.models import Avatar

class AvatarSelectionForm(forms.Form):
    """Form for selecting an avatar during registration or profile editing"""
    avatar_choice = forms.ChoiceField(
        choices=[],
        required=False,
        widget=forms.RadioSelect(attrs={'class': 'form-check-input'}),
        help_text="Choose an avatar for your profile"
    )
    custom_avatar = forms.ImageField(
        required=False,
        widget=forms.FileInput(attrs={'class': 'form-control'}),
        help_text="Or upload your own avatar (JPG, PNG, GIF, max 5MB)"
    )
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Get available avatars
        avatars = Avatar.objects.filter(is_active=True, avatar_type='shared')
        choices = [('', 'No avatar')]
        
        # Add default avatars by category
        for category in ['general', 'male', 'female']:
            default_avatar = avatars.filter(category=category, is_default=True).first()
            if default_avatar:
                choices.append((f'default_{category}', f'Default {category.title()} Avatar'))
        
        # Add other available avatars
        for avatar in avatars.filter(is_default=False):
            choices.append((f'avatar_{avatar.id}', f'{avatar.name} ({avatar.category})'))
        
        self.fields['avatar_choice'].choices = choices

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True, help_text='Required. Enter a valid email address.')
    remember_me = forms.BooleanField(required=False, initial=False)
    
    class Meta:
        model = User
        fields = ('username', 'email', 'password1', 'password2')
    
    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise forms.ValidationError('This email address is already registered.')
        return email
    
    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.is_active = False  # Users start as inactive until approved
        if commit:
            user.save()
        return user

class CustomAuthenticationForm(AuthenticationForm):
    remember_me = forms.BooleanField(required=False, initial=False)
    
    def clean(self):
        cleaned_data = self.cleaned_data
        username = cleaned_data.get('username')
        password = cleaned_data.get('password')
        
        if username and password:
            try:
                user = User.objects.get(username=username)
                # Check if password is correct first
                if user.check_password(password):
                    # Allow admin users to bypass status checks
                    if not user.is_staff and not user.is_superuser:
                        if not user.is_active:
                            raise forms.ValidationError('Your account is pending approval. Please wait for admin approval.')
                        elif user.profile.status == 'pending':
                            raise forms.ValidationError('Your account is pending approval. Please wait for admin approval.')
                        elif user.profile.status == 'suspended':
                            raise forms.ValidationError('Your account has been suspended. Please contact support.')
                        elif user.profile.status == 'banned':
                            raise forms.ValidationError('Your account has been banned.')
                else:
                    raise forms.ValidationError('Invalid username or password.')
            except User.DoesNotExist:
                raise forms.ValidationError('Invalid username or password.')
        
        return cleaned_data

class UserProfileForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['nickname', 'avatar', 'signature', 'birthday', 'gender']
        widgets = {
            'birthday': forms.DateInput(attrs={'type': 'date'}),
            'signature': forms.Textarea(attrs={'rows': 3}),
        }
    
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Only show avatars that are active
        self.fields['avatar'].queryset = Avatar.objects.filter(is_active=True)
        self.fields['avatar'].empty_label = "Select an avatar"

class CustomPasswordChangeForm(PasswordChangeForm):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        for field in self.fields.values():
            field.widget.attrs.update({'class': 'form-control'}) 