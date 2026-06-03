from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from django.db.models import Count
from listings.models import Listing, Category
from reviews.models import Review
from messaging.models import Message

User = get_user_model()


@staff_member_required
def admin_dashboard(request):
    stats = {
        'total_users': User.objects.count(),
        'active_users': User.objects.filter(is_active=True).count(),
        'total_listings': Listing.objects.count(),
        'active_listings': Listing.objects.filter(status='Actif').count(),
        'sold_listings': Listing.objects.filter(status='Vendu').count(),
        'total_messages': Message.objects.count(),
        'total_reviews': Review.objects.count(),
    }
    recent_listings = Listing.objects.select_related('owner', 'category').order_by('-created_at')[:10]
    recent_users = User.objects.order_by('-date_joined')[:10]
    return render(request, 'admin_custom/dashboard.html', {
        'stats': stats,
        'recent_listings': recent_listings,
        'recent_users': recent_users,
    })




@staff_member_required
def admin_listings(request):
    listings = Listing.objects.select_related('owner', 'category').order_by('-created_at')
    status_filter = request.GET.get('status', '')
    if status_filter:
        listings = listings.filter(status=status_filter)
    return render(request, 'admin_custom/listings.html', {
        'listings': listings,
        'status_filter': status_filter,
    })


@staff_member_required
def admin_edit_listing(request, pk):
    from listings.forms import ListingForm
    listing = get_object_or_404(Listing, pk=pk)
    if request.method == 'POST':
        form = ListingForm(request.POST, instance=listing)
        if form.is_valid():
            form.save()
            messages.success(request, f'Annonce "{listing.title}" modifiée.')
            return redirect('core:admin_listings')
    else:
        form = ListingForm(instance=listing)
    return render(request, 'admin_custom/edit_listing.html', {'form': form, 'listing': listing})


@staff_member_required
def admin_archive_listing(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    listing.status = 'Archivé'
    listing.save()
    messages.success(request, f'Annonce "{listing.title}" archivée.')
    return redirect('core:admin_listings')


@staff_member_required
def admin_delete_listing(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    if request.method == 'POST':
        title = listing.title
        listing.delete()
        messages.success(request, f'Annonce "{title}" supprimée.')
        return redirect('core:admin_listings')
    return render(request, 'admin_custom/confirm_delete.html', {
        'object': listing,
        'object_name': listing.title,
        'cancel_url': 'core:admin_listings',
    })


@staff_member_required
def admin_users(request):
    users = User.objects.annotate(
        listing_count=Count('listings')
    ).order_by('-date_joined')
    return render(request, 'admin_custom/users.html', {'users': users})


@staff_member_required
def admin_edit_user(request, pk):
    user = get_object_or_404(User, pk=pk)
    if request.method == 'POST':
        user.first_name = request.POST.get('first_name', user.first_name)
        user.last_name = request.POST.get('last_name', user.last_name)
        user.email = request.POST.get('email', user.email)
        user.username = user.email
        user.is_active = 'is_active' in request.POST
        user.is_staff = 'is_staff' in request.POST
        new_password = request.POST.get('new_password', '').strip()
        if new_password:
            user.set_password(new_password)
        if request.FILES.get('photo'):
            user.photo = request.FILES['photo']
        user.save()
        messages.success(request, f'Compte de {user.email} mis à jour.')
        return redirect('core:admin_users')
    return render(request, 'admin_custom/edit_user.html', {'u': user})


@staff_member_required
def admin_delete_user(request, pk):
    user = get_object_or_404(User, pk=pk)
    if user.is_staff:
        messages.error(request, 'Impossible de supprimer un compte admin.')
        return redirect('core:admin_users')
    if request.method == 'POST':
        email = user.email
        user.delete()
        messages.success(request, f'Compte {email} supprimé.')
        return redirect('core:admin_users')
    return render(request, 'admin_custom/confirm_delete.html', {
        'object': user,
        'object_name': user.email,
        'cancel_url': 'core:admin_users',
    })


@staff_member_required
def admin_toggle_user(request, pk):
    user = get_object_or_404(User, pk=pk)
    if user.is_staff:
        messages.error(request, 'Impossible de désactiver un compte admin.')
        return redirect('core:admin_users')
    user.is_active = not user.is_active
    user.save()
    status = 'activé' if user.is_active else 'désactivé'
    messages.success(request, f'Compte de {user.email} {status}.')
    return redirect('core:admin_users')


@staff_member_required
def admin_add_user(request):
    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        first_name = request.POST.get('first_name', '').strip()
        last_name = request.POST.get('last_name', '').strip()
        password = request.POST.get('password', '').strip()
        is_staff = 'is_staff' in request.POST
        if not email or not password:
            messages.error(request, 'Email et mot de passe sont obligatoires.')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Un compte avec cet email existe déjà.')
        else:
            User.objects.create_user(
                username=email, email=email, password=password,
                first_name=first_name, last_name=last_name, is_staff=is_staff
            )
            messages.success(request, f'Compte {email} créé avec succès.')
            return redirect('core:admin_users')
    return render(request, 'admin_custom/add_user.html')