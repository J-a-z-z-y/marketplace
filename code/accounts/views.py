from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, logout, authenticate, get_user_model
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .forms import RegisterForm, LoginForm, ProfileUpdateForm

User = get_user_model()


def register_view(request):
    """Handle user registration."""
    if request.user.is_authenticated:
        return redirect('core:home')
    if request.method == 'POST':
        form = RegisterForm(request.POST, request.FILES)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, 'Compte créé avec succès ! Bienvenue sur Marketplace.')
            return redirect('core:home')
    else:
        form = RegisterForm()
    return render(request, 'accounts/register.html', {'form': form})


def login_view(request):
    """Handle user login."""
    if request.user.is_authenticated:
        return redirect('core:home')
    if request.method == 'POST':
        form = LoginForm(request, data=request.POST)
        if form.is_valid():
            user = form.get_user()
            login(request, user)
            messages.success(request, f'Bienvenue, {user.first_name} !')
            next_url = request.GET.get('next', 'core:home')
            return redirect(next_url)
        else:
            messages.error(request, 'Email ou mot de passe incorrect.')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


@login_required
def logout_view(request):
    """Handle user logout."""
    logout(request)
    messages.success(request, 'Vous avez été déconnecté.')
    return redirect('core:home')


@login_required
def profile_view(request):
    """Display and update current user's profile."""
    if request.method == 'POST':
        form = ProfileUpdateForm(request.POST, request.FILES, instance=request.user)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profil mis à jour avec succès.')
            return redirect('accounts:profile')
    else:
        form = ProfileUpdateForm(instance=request.user)

    user_listings = request.user.listings.all().order_by('-created_at')
    reviews = request.user.reviews_received.all().order_by('-created_at')
    unread_count = _get_unread_count(request.user)

    return render(request, 'accounts/profile.html', {
        'form': form,
        'user_listings': user_listings,
        'reviews': reviews,
        'unread_count': unread_count,
        'avg_rating': request.user.get_average_rating(),
    })


def public_profile_view(request, pk):
    """Display a user's public profile."""
    profile_user = get_object_or_404(User, pk=pk)
    listings = profile_user.listings.filter(status='Actif').order_by('-created_at')
    reviews = profile_user.reviews_received.all().order_by('-created_at')
    return render(request, 'accounts/public_profile.html', {
        'profile_user': profile_user,
        'listings': listings,
        'reviews': reviews,
        'avg_rating': profile_user.get_average_rating(),
    })


def _get_unread_count(user):
    """Helper to get unread message count for a user."""
    from messaging.models import Message, ConversationParticipant
    participant_ids = ConversationParticipant.objects.filter(user=user).values_list('conversation_id', flat=True)
    return Message.objects.filter(
        conversation_id__in=participant_ids,
        is_read=False
    ).exclude(sender=user).count()
