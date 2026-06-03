from django.urls import path
from . import views, admin_views

app_name = 'core'

urlpatterns = [
    path('', views.home, name='home'),
    # Moderation dashboard
    path('moderation/', admin_views.admin_dashboard, name='admin_dashboard'),
    # Listings management
    path('moderation/listings/', admin_views.admin_listings, name='admin_listings'),
    path('moderation/listings/<int:pk>/edit/', admin_views.admin_edit_listing, name='admin_edit_listing'),
    path('moderation/listings/<int:pk>/archive/', admin_views.admin_archive_listing, name='admin_archive_listing'),
    path('moderation/listings/<int:pk>/delete/', admin_views.admin_delete_listing, name='admin_delete_listing'),
    # Users management
    path('moderation/users/', admin_views.admin_users, name='admin_users'),
    path('moderation/users/add/', admin_views.admin_add_user, name='admin_add_user'),
    path('moderation/users/<int:pk>/edit/', admin_views.admin_edit_user, name='admin_edit_user'),
    path('moderation/users/<int:pk>/delete/', admin_views.admin_delete_user, name='admin_delete_user'),
    path('moderation/users/<int:pk>/toggle/', admin_views.admin_toggle_user, name='admin_toggle_user'),
]
