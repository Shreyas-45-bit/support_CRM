from django.contrib import admin
from .models import Ticket, Comment

@admin.register(Ticket)
class TicketAdmin(admin.ModelAdmin):
    # Columns to show in the list view
    list_display = ('ticket_id', 'subject', 'customer_name', 'status', 'created_at')
    
    # Add a filter sidebar on the right
    list_filter = ('status', 'created_at')
    
    # Add a search bar at the top
    search_fields = ('ticket_id', 'subject', 'customer_name', 'customer_email')
    
    # Make ticket_id read-only so admins can't accidentally change it
    readonly_fields = ('ticket_id', 'created_at', 'updated_at')

@admin.register(Comment)
class CommentAdmin(admin.ModelAdmin):
    list_display = ('ticket', 'created_at', 'content_snippet')
    search_fields = ('ticket__ticket_id', 'content')
    
    def content_snippet(self, obj):
        # Only show the first 50 chars in the list view
        return obj.content[:50] + '...' if len(obj.content) > 50 else obj.content
    content_snippet.short_description = 'Content'
