from django.contrib import admin
from .models import Avatar

@admin.register(Avatar)
class AvatarAdmin(admin.ModelAdmin):
    list_display = ('name', 'avatar_type', 'category', 'is_default', 'is_active', 'uploaded_by', 'file_size_mb', 'created_at')
    list_filter = ('avatar_type', 'category', 'is_default', 'is_active', 'created_at')
    search_fields = ('name', 'uploaded_by__username')
    readonly_fields = ('created_at', 'updated_at', 'file_size_mb')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Avatar Information', {
            'fields': ('name', 'image', 'avatar_type', 'category')
        }),
        ('Settings', {
            'fields': ('is_default', 'is_active')
        }),
        ('Upload Details', {
            'fields': ('uploaded_by', 'file_size_mb')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['activate_avatars', 'deactivate_avatars', 'set_as_default']
    
    def activate_avatars(self, request, queryset):
        updated = queryset.update(is_active=True)
        self.message_user(request, f'{updated} avatars were successfully activated.')
    activate_avatars.short_description = "Activate selected avatars"
    
    def deactivate_avatars(self, request, queryset):
        updated = queryset.update(is_active=False)
        self.message_user(request, f'{updated} avatars were successfully deactivated.')
    deactivate_avatars.short_description = "Deactivate selected avatars"
    
    def set_as_default(self, request, queryset):
        if queryset.count() != 1:
            self.message_user(request, 'Please select exactly one avatar to set as default.')
            return
        
        avatar = queryset.first()
        # Unset other defaults in the same category
        Avatar.objects.filter(
            category=avatar.category,
            is_default=True,
            avatar_type='shared'
        ).exclude(pk=avatar.pk).update(is_default=False)
        
        avatar.is_default = True
        avatar.save()
        self.message_user(request, f'{avatar.name} was set as default for {avatar.get_category_display()} category.')
    set_as_default.short_description = "Set selected avatar as default"
    
    def get_queryset(self, request):
        qs = super().get_queryset(request)
        return qs.select_related('uploaded_by')
