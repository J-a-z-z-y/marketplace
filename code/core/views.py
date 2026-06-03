from django.shortcuts import render
from listings.models import Listing, Category


def home(request):
    """Homepage with latest listings and categories."""
    latest_listings = Listing.objects.filter(status='Actif').select_related(
        'owner', 'category'
    ).prefetch_related('photos').order_by('-created_at')[:12]

    categories = Category.objects.all()

    return render(request, 'core/home.html', {
        'listings': latest_listings,
        'categories': categories,
    })
