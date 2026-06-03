from django.contrib import admin
from .models import Review


@admin.register(Review)
class ReviewAdmin(admin.ModelAdmin):
    list_display = ['reviewer', 'reviewed', 'rating', 'created_at']
    list_filter = ['rating']
    search_fields = ['reviewer__email', 'reviewed__email', 'comment']
    readonly_fields = ['created_at']
    ordering = ['-created_at']
