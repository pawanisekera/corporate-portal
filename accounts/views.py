from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .forms import CustomUserCreationForm, CustomAuthenticationForm, UserProfileForm, CustomPasswordChangeForm, AvatarSelectionForm
from .models import UserProfile, UserMessage
from avatars.models import Avatar
from django.db import models

def home(request):
    """Home page view"""
    if request.user.is_authenticated:
        if request.user.is_staff:
            return redirect('admin_dashboard')
        else:
            return redirect('user_dashboard')
    return render(request, 'accounts/home.html')

def register(request):
    if request.method == 'POST':
        form = CustomUserCreationForm(request.POST)
        avatar_form = AvatarSelectionForm(request.POST, request.FILES)
        
        if form.is_valid() and avatar_form.is_valid():
            user = form.save()
            
            # Handle avatar selection
            avatar_choice = avatar_form.cleaned_data.get('avatar_choice')
            custom_avatar = avatar_form.cleaned_data.get('custom_avatar')
            
            if custom_avatar:
                # Create a custom avatar for the user
                avatar = Avatar.objects.create(
                    name=f"{user.username}'s Avatar",
                    image=custom_avatar,
                    avatar_type='custom',
                    category='general',
                    uploaded_by=user,
                    is_active=True
                )
                user.profile.avatar = avatar
                user.profile.save()
            elif avatar_choice:
                if avatar_choice.startswith('default_'):
                    # Get default avatar by category
                    category = avatar_choice.replace('default_', '')
                    default_avatar = Avatar.objects.filter(
                        category=category,
                        is_default=True,
                        avatar_type='shared',
                        is_active=True
                    ).first()
                    if default_avatar:
                        user.profile.avatar = default_avatar
                        user.profile.save()
                elif avatar_choice.startswith('avatar_'):
                    # Get specific avatar
                    avatar_id = avatar_choice.replace('avatar_', '')
                    try:
                        avatar = Avatar.objects.get(id=avatar_id, is_active=True)
                        user.profile.avatar = avatar
                        user.profile.save()
                    except Avatar.DoesNotExist:
                        pass
            
            messages.success(request, 'Registration successful! Please wait for admin approval.')
            return redirect('login')
    else:
        form = CustomUserCreationForm()
        avatar_form = AvatarSelectionForm()
    
    return render(request, 'accounts/register.html', {'form': form, 'avatar_form': avatar_form})

def user_login(request):
    if request.method == 'POST':
        form = CustomAuthenticationForm(request, data=request.POST)
        if form.is_valid():
            username = form.cleaned_data.get('username')
            password = form.cleaned_data.get('password')
            remember_me = form.cleaned_data.get('remember_me')
            
            # Get user and login
            user = User.objects.get(username=username)
            login(request, user)
            if not remember_me:
                request.session.set_expiry(0)
            
            # Redirect based on user role
            if user.is_staff:
                return redirect('admin_dashboard')
            else:
                return redirect('user_dashboard')
    else:
        form = CustomAuthenticationForm()
    
    return render(request, 'accounts/login.html', {'form': form})

@login_required
def user_dashboard(request):
    user = request.user
    profile = user.profile
    
    # Get all messages for unread count
    all_messages = UserMessage.objects.filter(recipient=user)
    unread_count = all_messages.filter(is_read=False).count()
    
    # Get recent messages (limited to 10)
    messages_list = all_messages[:10]
    
    context = {
        'user': user,
        'profile': profile,
        'messages': messages_list,
        'unread_count': unread_count,
    }
    return render(request, 'accounts/user_dashboard.html', context)

@login_required
def edit_profile(request):
    if request.method == 'POST':
        form = UserProfileForm(request.POST, instance=request.user.profile)
        avatar_form = AvatarSelectionForm(request.POST, request.FILES)
        
        if form.is_valid() and avatar_form.is_valid():
            # Save profile form
            form.save()
            
            # Handle avatar selection
            avatar_choice = avatar_form.cleaned_data.get('avatar_choice')
            custom_avatar = avatar_form.cleaned_data.get('custom_avatar')
            
            if custom_avatar:
                # Create a custom avatar for the user
                avatar = Avatar.objects.create(
                    name=f"{request.user.username}'s Avatar",
                    image=custom_avatar,
                    avatar_type='custom',
                    category='general',
                    uploaded_by=request.user,
                    is_active=True
                )
                request.user.profile.avatar = avatar
                request.user.profile.save()
            elif avatar_choice:
                if avatar_choice.startswith('default_'):
                    # Get default avatar by category
                    category = avatar_choice.replace('default_', '')
                    default_avatar = Avatar.objects.filter(
                        category=category,
                        is_default=True,
                        avatar_type='shared',
                        is_active=True
                    ).first()
                    if default_avatar:
                        request.user.profile.avatar = default_avatar
                        request.user.profile.save()
                elif avatar_choice.startswith('avatar_'):
                    # Get specific avatar
                    avatar_id = avatar_choice.replace('avatar_', '')
                    try:
                        avatar = Avatar.objects.get(id=avatar_id, is_active=True)
                        request.user.profile.avatar = avatar
                        request.user.profile.save()
                    except Avatar.DoesNotExist:
                        pass
            
            messages.success(request, 'Profile updated successfully!')
            return redirect('user_dashboard')
    else:
        form = UserProfileForm(instance=request.user.profile)
        avatar_form = AvatarSelectionForm()
    
    context = {
        'form': form,
        'avatar_form': avatar_form,
        'avatars': Avatar.objects.filter(is_active=True),
    }
    return render(request, 'accounts/edit_profile.html', context)

@login_required
def change_password(request):
    if request.method == 'POST':
        form = CustomPasswordChangeForm(request.user, request.POST)
        if form.is_valid():
            form.save()
            messages.success(request, 'Password changed successfully!')
            return redirect('user_dashboard')
    else:
        form = CustomPasswordChangeForm(request.user)
    
    return render(request, 'accounts/change_password.html', {'form': form})

@login_required
def view_messages(request):
    messages_list = UserMessage.objects.filter(recipient=request.user)
    
    # Mark messages as read
    unread_messages = messages_list.filter(is_read=False)
    unread_messages.update(is_read=True)
    
    context = {
        'messages': messages_list,
    }
    return render(request, 'accounts/messages.html', context)

@login_required
def user_logout(request):
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('home')

@login_required
def avatar_gallery(request):
    """Display available avatars for users to browse"""
    avatars = Avatar.objects.filter(is_active=True, avatar_type='shared').order_by('category', 'name')
    
    # Group avatars by category
    avatar_categories = {}
    for avatar in avatars:
        if avatar.category not in avatar_categories:
            avatar_categories[avatar.category] = []
        avatar_categories[avatar.category].append(avatar)
    
    context = {
        'avatar_categories': avatar_categories,
        'total_avatars': avatars.count(),
    }
    return render(request, 'accounts/avatar_gallery.html', context)

# Admin views
@login_required
def admin_dashboard(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('user_dashboard')
    
    # Get statistics
    total_users = User.objects.count()
    pending_users = UserProfile.objects.filter(status='pending').count()
    active_users = UserProfile.objects.filter(status='active').count()
    banned_users = UserProfile.objects.filter(status='banned').count()
    
    # Recent registrations
    recent_users = User.objects.filter(profile__status='pending').order_by('-date_joined')[:5]
    
    context = {
        'total_users': total_users,
        'pending_users': pending_users,
        'active_users': active_users,
        'banned_users': banned_users,
        'recent_users': recent_users,
    }
    return render(request, 'accounts/admin_dashboard.html', context)

@login_required
def user_management(request):
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('user_dashboard')
    
    users = User.objects.all().order_by('-date_joined')
    
    # Filter by status
    status_filter = request.GET.get('status')
    if status_filter:
        users = users.filter(profile__status=status_filter)
    
    # Search by username or email
    search_query = request.GET.get('search')
    if search_query:
        users = users.filter(
            models.Q(username__icontains=search_query) |
            models.Q(email__icontains=search_query) |
            models.Q(first_name__icontains=search_query) |
            models.Q(last_name__icontains=search_query)
        )
    
    context = {
        'users': users,
        'status_filter': status_filter,
        'search_query': search_query,
    }
    return render(request, 'accounts/user_management.html', context)

@login_required
@require_POST
def approve_user(request, user_id):
    if not request.user.is_staff:
        return JsonResponse({'success': False, 'message': 'Access denied'})
    
    user = get_object_or_404(User, id=user_id)
    user.profile.status = 'active'
    user.profile.save()
    user.is_active = True
    user.save()
    
    return JsonResponse({'success': True, 'message': f'User {user.username} approved successfully'})

@login_required
@require_POST
def reject_user(request, user_id):
    if not request.user.is_staff:
        return JsonResponse({'success': False, 'message': 'Access denied'})
    
    user = get_object_or_404(User, id=user_id)
    user.profile.status = 'banned'
    user.profile.save()
    user.is_active = False
    user.save()
    
    return JsonResponse({'success': True, 'message': f'User {user.username} rejected'})

@login_required
@require_POST
def suspend_user(request, user_id):
    if not request.user.is_staff:
        return JsonResponse({'success': False, 'message': 'Access denied'})
    
    user = get_object_or_404(User, id=user_id)
    user.profile.status = 'suspended'
    user.profile.save()
    
    return JsonResponse({'success': True, 'message': f'User {user.username} suspended'})

@login_required
@require_POST
def delete_user(request, user_id):
    if not request.user.is_staff:
        return JsonResponse({'success': False, 'message': 'Access denied'})
    
    user = get_object_or_404(User, id=user_id)
    username = user.username
    user.delete()
    
    return JsonResponse({'success': True, 'message': f'User {username} deleted successfully'})
