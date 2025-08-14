from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import Avatar
from .forms import AvatarForm

@login_required
def avatar_list(request):
    """List all avatars"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('user_dashboard')
    
    avatars = Avatar.objects.all()
    
    # Filter by type
    avatar_type = request.GET.get('type')
    if avatar_type:
        avatars = avatars.filter(avatar_type=avatar_type)
    
    # Filter by category
    category = request.GET.get('category')
    if category:
        avatars = avatars.filter(category=category)
    
    context = {
        'avatars': avatars,
        'avatar_type': avatar_type,
        'category': category,
    }
    return render(request, 'avatars/avatar_list.html', context)

@login_required
def upload_avatar(request):
    """Upload a new avatar"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('user_dashboard')
    
    if request.method == 'POST':
        form = AvatarForm(request.POST, request.FILES)
        if form.is_valid():
            avatar = form.save(commit=False)
            avatar.uploaded_by = request.user
            avatar.save()
            messages.success(request, 'Avatar uploaded successfully!')
            return redirect('avatar_list')
    else:
        form = AvatarForm()
    
    context = {
        'form': form,
    }
    return render(request, 'avatars/upload_avatar.html', context)

@login_required
def avatar_detail(request, avatar_id):
    """View avatar details"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('user_dashboard')
    
    avatar = get_object_or_404(Avatar, id=avatar_id)
    
    context = {
        'avatar': avatar,
    }
    return render(request, 'avatars/avatar_detail.html', context)

@login_required
def edit_avatar(request, avatar_id):
    """Edit an avatar"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('user_dashboard')
    
    avatar = get_object_or_404(Avatar, id=avatar_id)
    
    if request.method == 'POST':
        form = AvatarForm(request.POST, request.FILES, instance=avatar)
        if form.is_valid():
            form.save()
            messages.success(request, 'Avatar updated successfully!')
            return redirect('avatar_list')
    else:
        form = AvatarForm(instance=avatar)
    
    context = {
        'form': form,
        'avatar': avatar,
    }
    return render(request, 'avatars/edit_avatar.html', context)

@login_required
@require_POST
def delete_avatar(request, avatar_id):
    """Delete an avatar"""
    if not request.user.is_staff:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': 'Access denied'})
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('avatar_list')
    
    avatar = get_object_or_404(Avatar, id=avatar_id)
    avatar_name = avatar.name
    avatar.delete()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'message': f'Avatar "{avatar_name}" deleted successfully'})
    else:
        messages.success(request, f'Avatar "{avatar_name}" deleted successfully')
        return redirect('avatar_list')


