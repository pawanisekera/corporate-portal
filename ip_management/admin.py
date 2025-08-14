from django.contrib import admin
from .models import BannedIP

@admin.register(BannedIP)
class BannedIPAdmin(admin.ModelAdmin):
    list_display = ('ip_address', 'display_ip', 'scope', 'action_blocked', 'is_active', 'banned_by', 'created_at')
    list_filter = ('scope', 'action_blocked', 'is_active', 'created_at')
    search_fields = ('ip_address', 'reason', 'banned_by__username')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('IP Information', {
            'fields': ('ip_address', 'scope', 'action_blocked')
        }),
        ('Ban Details', {
            'fields': ('reason', 'banned_by')
        }),
        ('Status', {
            'fields': ('is_active',)
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_bans', 'deactivate_bans']
    
    def activate_bans(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} IP bans were successfully activated.')
    activate_bans.short_description = "Activate selected IP bans"
    
    def deactivate_bans(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} IP bans were successfully deactivated.')
    deactivate_bans.short_description = "Deactivate selected IP bans"
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('banned_by')
    
    def save_model(self, request, obj, form, change):
        if not change:  # Only set banned_by on creation
            obj.banned_by = request.user
        super().save_model(request, obj, form, change)
