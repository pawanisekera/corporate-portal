from django.http import HttpResponseForbidden
from django.shortcuts import render
from .models import BannedIP

class IPBanMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        # Get the client IP address
        client_ip = self.get_client_ip(request)
        
        # Check if the IP is banned
        if self.is_ip_banned(client_ip, request):
            return self.handle_banned_ip(request, client_ip)
        
        response = self.get_response(request)
        return response
    
    def get_client_ip(self, request):
        """Get the real IP address of the client"""
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            ip = x_forwarded_for.split(',')[0]
        else:
            ip = request.META.get('REMOTE_ADDR')
        return ip
    
    def is_ip_banned(self, ip_address, request):
        """Check if the IP address is banned for the current action"""
        banned_ips = BannedIP.objects.filter(is_active=True)
        
        for banned_ip in banned_ips:
            if banned_ip.matches_ip(ip_address):
                # Check if the action is blocked
                action = self.get_current_action(request)
                if self.is_action_blocked(banned_ip.action_blocked, action):
                    return True
        return False
    
    def get_current_action(self, request):
        """Determine the current action based on the request"""
        path = request.path.lower()
        
        # Check for login action
        if 'login' in path or (request.method == 'POST' and request.POST.get('username')):
            return 'login'
        # Check for registration action
        elif 'register' in path or 'signup' in path or (request.method == 'POST' and 'register' in path):
            return 'registration'
        else:
            return 'general'
    
    def is_action_blocked(self, banned_action, current_action):
        """Check if the current action is blocked by the ban"""
        if banned_action == 'all':
            return True
        elif banned_action == 'full_site':
            return True
        elif banned_action == 'login' and current_action == 'login':
            return True
        elif banned_action == 'registration' and current_action == 'registration':
            return True
        # For 'general' actions, only block if it's 'all' or 'full_site'
        elif current_action == 'general':
            return banned_action in ['all', 'full_site']
        return False
    
    def handle_banned_ip(self, request, ip_address):
        """Handle requests from banned IPs"""
        # Log the banned IP access attempt
        banned_ip = BannedIP.objects.filter(
            is_active=True
        ).filter(
            ip_address__contains='*'
        ).first()
        
        if not banned_ip:
            banned_ip = BannedIP.objects.filter(
                is_active=True,
                ip_address=ip_address
            ).first()
        
        context = {
            'ip_address': ip_address,
            'reason': banned_ip.reason if banned_ip else 'IP address is banned',
            'banned_at': banned_ip.created_at if banned_ip else None,
        }
        
        return render(request, 'ip_management/banned_ip.html', context, status=403) 