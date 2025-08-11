from django.contrib import admin
from .models import Activity, Comment

@admin.register(Activity)
class ActivityAdmin(admin.ModelAdmin):
    list_display = ['title', 'activity_type', 'rating', 'location', 'created_at']
    list_filter = ['activity_type', 'rating', 'created_at']
    search_fields = ['title', 'location', 'activity_type']
    readonly_fields = ['created_at', 'updated_at']

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ['user', 'activity', 'content_preview', 'created_at', 'parent']
    list_filter = ['created_at', 'activity']
    search_fields = ['user__username', 'content', 'activity__title']
    readonly_fields = ['created_at', 'updated_at']
    
    def content_preview(self, obj):
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_preview.short_description = 'Content'
