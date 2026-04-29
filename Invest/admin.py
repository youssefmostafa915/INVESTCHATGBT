from django.contrib import admin
from django.utils.html import format_html
from .models import Profile
import logging

logger = logging.getLogger(__name__)


@admin.register(Profile)
class ProfileAdmin(admin.ModelAdmin):
    """
    Admin interface for Profile model
    """
    list_display = ('username', 'email', 'profile_image_display', 'created_at')
    list_filter = ('created_at', 'updated_at')
    search_fields = ('user__username', 'user__email')
    readonly_fields = ('created_at', 'updated_at', 'profile_image_preview')
    
    fieldsets = (
        ('User Information', {
            'fields': ('user',)
        }),
        ('Profile Picture', {
            'fields': ('profile_image', 'profile_image_preview')
        }),
        ('Timestamps', {
            'fields': ('created_at', 'updated_at'),
            'classes': ('collapse',)
        }),
    )
    
    def username(self, obj):
        """Display username"""
        return obj.user.username
    username.short_description = 'Username'
    
    def email(self, obj):
        """Display email"""
        return obj.user.email
    email.short_description = 'Email'
    
    def profile_image_display(self, obj):
        """Display profile image thumbnail in list"""
        if obj.profile_image:
            return format_html(
                '<img src="{}" width="50" height="50" style="border-radius: 50%;"/>',
                obj.profile_image.url
            )
        return 'No image'
    profile_image_display.short_description = 'Profile Image'
    
    def profile_image_preview(self, obj):
        """Display profile image preview in detail view"""
        if obj.profile_image:
            return format_html(
                '<img src="{}" width="200" height="200" style="border-radius: 8px;"/>',
                obj.profile_image.url
            )
        return 'No image uploaded'
    profile_image_preview.short_description = 'Image Preview'
    
    def save_model(self, request, obj, form, change):
        """Log when profile is saved"""
        if change:
            logger.info(f"Profile updated by {request.user.username}: {obj.user.username}")
        super().save_model(request, obj, form, change)
    
    def delete_model(self, request, obj):
        """Log when profile is deleted"""
        logger.warning(f"Profile deleted by {request.user.username}: {obj.user.username}")
        super().delete_model(request, obj)