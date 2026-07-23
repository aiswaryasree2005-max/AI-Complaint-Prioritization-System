from django.contrib import admin
from .models import Complaint


@admin.register(Complaint)
class ComplaintAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'category', 'priority', 'department', 'status', 'created_at')
    list_filter = ('priority', 'status', 'category', 'department')
    search_fields = ('complaint_text', 'summary', 'user__username')
    readonly_fields = ('created_at', 'updated_at')
