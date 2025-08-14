from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from .models import BannedIP
from .forms import BannedIPForm

@login_required
def banned_ip_list(request):
    """List all banned IPs"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('user_dashboard')
    
    banned_ips = BannedIP.objects.all()
    
    # Filter by scope
    scope = request.GET.get('scope')
    if scope:
        banned_ips = banned_ips.filter(scope=scope)
    
    # Filter by action
    action = request.GET.get('action')
    if action:
        banned_ips = banned_ips.filter(action_blocked=action)
    
    # Filter by status
    status = request.GET.get('status')
    if status == 'active':
        banned_ips = banned_ips.filter(is_active=True)
    elif status == 'inactive':
        banned_ips = banned_ips.filter(is_active=False)
    
    context = {
        'banned_ips': banned_ips,
        'scope': scope,
        'action': action,
        'status': status,
    }
    return render(request, 'ip_management/banned_ip_list.html', context)

@login_required
def add_banned_ip(request):
    """Add a new banned IP"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('user_dashboard')
    
    if request.method == 'POST':
        form = BannedIPForm(request.POST)
        if form.is_valid():
            banned_ip = form.save(commit=False)
            banned_ip.banned_by = request.user
            banned_ip.save()
            messages.success(request, 'IP address banned successfully!')
            return redirect('banned_ip_list')
    else:
        form = BannedIPForm()
    
    context = {
        'form': form,
    }
    return render(request, 'ip_management/add_banned_ip.html', context)

@login_required
def edit_banned_ip(request, ban_id):
    """Edit a banned IP"""
    if not request.user.is_staff:
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('user_dashboard')
    
    banned_ip = get_object_or_404(BannedIP, id=ban_id)
    
    if request.method == 'POST':
        form = BannedIPForm(request.POST, instance=banned_ip)
        if form.is_valid():
            form.save()
            messages.success(request, 'Banned IP updated successfully!')
            return redirect('banned_ip_list')
    else:
        form = BannedIPForm(instance=banned_ip)
    
    context = {
        'form': form,
        'banned_ip': banned_ip,
    }
    return render(request, 'ip_management/edit_banned_ip.html', context)

@login_required
@require_POST
def delete_banned_ip(request, ban_id):
    """Delete a banned IP"""
    if not request.user.is_staff:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': 'Access denied'})
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('banned_ip_list')
    
    banned_ip = get_object_or_404(BannedIP, id=ban_id)
    ip_address = banned_ip.ip_address
    banned_ip.delete()
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True, 'message': f'IP "{ip_address}" unbanned successfully'})
    else:
        messages.success(request, f'IP "{ip_address}" unbanned successfully')
        return redirect('banned_ip_list')

@login_required
@require_POST
def toggle_banned_ip(request, ban_id):
    """Toggle banned IP status"""
    if not request.user.is_staff:
        if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
            return JsonResponse({'success': False, 'message': 'Access denied'})
        messages.error(request, 'Access denied. Admin privileges required.')
        return redirect('banned_ip_list')
    
    banned_ip = get_object_or_404(BannedIP, id=ban_id)
    banned_ip.is_active = not banned_ip.is_active
    banned_ip.save()
    
    status = 'activated' if banned_ip.is_active else 'deactivated'
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({
            'success': True, 
            'message': f'IP "{banned_ip.ip_address}" {status} successfully',
            'is_active': banned_ip.is_active
        })
    else:
        messages.success(request, f'IP "{banned_ip.ip_address}" {status} successfully')
        return redirect('banned_ip_list')
