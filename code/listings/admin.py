from django.contrib import admin
from .models import Category, Listing, Photo


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ['name', 'slug', 'get_listing_count']
    prepopulated_fields = {'slug': ('name',)}


class PhotoInline(admin.TabularInline):
    model = Photo
    extra = 1


@admin.register(Listing)
class ListingAdmin(admin.ModelAdmin):
    list_display = ['title', 'owner', 'category', 'price', 'city', 'status', 'created_at']
    list_filter = ['status', 'category', 'city']
    search_fields = ['title', 'description', 'owner__email']
    inlines = [PhotoInline]
    actions = ['mark_sold', 'mark_archived']

    def mark_sold(self, request, queryset):
        queryset.update(status='Vendu')
    mark_sold.short_description = 'Marquer comme vendu'

    def mark_archived(self, request, queryset):
        queryset.update(status='Archivé')
    mark_archived.short_description = 'Archiver'
