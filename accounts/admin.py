from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from django.contrib.auth.models import User
from .models import UserProfile, UserMessage

class UserProfileInline(admin.StackedInline):
    model = UserProfile
    can_delete = False
    verbose_name_plural = 'Profile'

class UserAdmin(BaseUserAdmin):
    inlines = (UserProfileInline,)
    list_display = ('username', 'email', 'first_name', 'last_name', 'get_status', 'get_points', 'date_joined', 'is_staff')
    list_filter = ('profile__status', 'is_staff', 'is_active', 'date_joined')
    search_fields = ('username', 'email', 'first_name', 'last_name')
    ordering = ('-date_joined',)
    
    def get_status(self, obj):
        return obj.profile.get_status_display()
    get_status.short_description = 'Status'
    
    def get_points(self, obj):
        return obj.profile.points
    get_points.short_description = 'Points'
    
    actions = ['approve_users', 'suspend_users', 'ban_users']
    
    def approve_users(self, request, queryset):
        updated = queryset.update(is_active=True)
        UserProfile.objects.filter(user__in=queryset).update(status='active')
        self.message_user(request, f'{updated} users were successfully approved.')
    approve_users.short_description = "Approve selected users"
    
    def suspend_users(self, request, queryset):
        UserProfile.objects.filter(user__in=queryset).update(status='suspended')
        self.message_user(request, f'{queryset.count()} users were successfully suspended.')
    suspend_users.short_description = "Suspend selected users"
    
    def ban_users(self, request, queryset):
        updated = queryset.update(is_active=False)
        UserProfile.objects.filter(user__in=queryset).update(status='banned')
        self.message_user(request, f'{updated} users were successfully banned.')
    ban_users.short_description = "Ban selected users"

@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ('user', 'nickname', 'status', 'points', 'gender', 'created_at')
    list_filter = ('status', 'gender', 'created_at')
    search_fields = ('user__username', 'user__email', 'nickname')
    readonly_fields = ('created_at', 'updated_at')
    ordering = ('-created_at',)
    
    fieldsets = (
        ('User Information', {
            'fields': ('user', 'nickname', 'avatar', 'signature')
        }),
        ('Personal Details', {
            'fields': ('birthday', 'gender')
        }),
        ('Status & Points', {
            'fields': ('status', 'points')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['approve_profiles', 'suspend_profiles', 'ban_profiles']
    
    def approve_profiles(self, request, queryset):
        updated = queryset.update(status='active')
        User.objects.filter(profile__in=queryset).update(is_active=True)
        self.message_user(request, f'{updated} profiles were successfully approved.')
    approve_profiles.short_description = "Approve selected profiles"
    
    def suspend_profiles(self, request, queryset):
        updated = queryset.update(status='suspended')
        self.message_user(request, f'{updated} profiles were successfully suspended.')
    suspend_profiles.short_description = "Suspend selected profiles"
    
    def ban_profiles(self, request, queryset):
        updated = queryset.update(status='banned')
        User.objects.filter(profile__in=queryset).update(is_active=False)
        self.message_user(request, f'{updated} profiles were successfully banned.')
    ban_profiles.short_description = "Ban selected profiles"

@admin.register(UserMessage)
class UserMessageAdmin(admin.ModelAdmin):
    list_display = ('recipient', 'subject', 'message_type', 'is_read', 'created_at')
    list_filter = ('message_type', 'is_read', 'created_at')
    search_fields = ('recipient__username', 'recipient__email', 'subject', 'content')
    readonly_fields = ('created_at',)
    ordering = ('-created_at',)
    
    fieldsets = (
        ('Message Details', {
            'fields': ('recipient', 'subject', 'content', 'message_type')
        }),
        ('Status', {
            'fields': ('is_read',)
        }),
        ('Timestamps', {
            'fields': ('created_at',),
            'classes': ('collapse',)
        }),
    )
    
    actions = ['mark_as_read', 'mark_as_unread']
    
    def mark_as_read(self, request, queryset):
        updated = queryset.update(is_read=True)
        self.message_user(request, f'{updated} messages were marked as read.')
    mark_as_read.short_description = "Mark selected messages as read"
    
    def mark_as_unread(self, request, queryset):
        updated = queryset.update(is_read=False)
        self.message_user(request, f'{updated} messages were marked as unread.')
    mark_as_unread.short_description = "Mark selected messages as unread"

# Re-register UserAdmin
admin.site.unregister(User)
admin.site.register(User, UserAdmin)
