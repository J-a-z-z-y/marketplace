from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.core.paginator import Paginator
from django.http import HttpResponseForbidden
from .models import Listing, Photo, Category
from .forms import ListingForm, PhotoUploadForm, SearchForm
from reviews.models import Review
from reviews.forms import ReviewForm


def listing_list(request):
    form = SearchForm(request.GET)
    listings = Listing.objects.filter(status='Actif').select_related('owner', 'category')

    if form.is_valid():
        q = form.cleaned_data.get('q')
        category = form.cleaned_data.get('category')
        city = form.cleaned_data.get('city')
        price_min = form.cleaned_data.get('price_min')
        price_max = form.cleaned_data.get('price_max')
        sort = form.cleaned_data.get('sort') or '-created_at'

        if q:
            listings = listings.filter(title__icontains=q) | listings.filter(description__icontains=q)
            listings = listings.distinct()
        if category:
            listings = listings.filter(category=category)
        if city:
            listings = listings.filter(city__icontains=city)
        if price_min:
            listings = listings.filter(price__gte=price_min)
        if price_max:
            listings = listings.filter(price__lte=price_max)

        listings = listings.order_by(sort)
    else:
        listings = listings.order_by('-created_at')

    paginator = Paginator(listings, 10)
    page_number = request.GET.get('page')
    page_obj = paginator.get_page(page_number)

    return render(request, 'listings/list.html', {
        'form': form,
        'page_obj': page_obj,
        'listings': page_obj,
        'categories': Category.objects.all(),
    })


def listing_detail(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    photos = listing.photos.all()
    reviews = listing.owner.reviews_received.all().order_by('-created_at')[:5]
    avg_rating = listing.owner.get_average_rating()

    
    existing_conversation = None
    if request.user.is_authenticated and request.user != listing.owner:
        from messaging.models import Conversation
        convs = Conversation.objects.filter(listing=listing)
        for conv in convs:
            if conv.participants.filter(user=request.user).exists():
                existing_conversation = conv
                break

    
    review_form = None
    already_reviewed = False
    can_review = False

    if request.user.is_authenticated and request.user != listing.owner:
        already_reviewed = Review.objects.filter(
            reviewer=request.user,
            reviewed=listing.owner
        ).exists()
        can_review = not already_reviewed

        if request.method == 'POST' and 'submit_review' in request.POST:
            review_form = ReviewForm(request.POST)
            if review_form.is_valid():
                review = review_form.save(commit=False)
                review.reviewer = request.user
                review.reviewed = listing.owner
                review.save()
                messages.success(request, 'Votre avis a été publié !')
                return redirect('listings:detail', pk=pk)
        else:
            review_form = ReviewForm()

    return render(request, 'listings/detail.html', {
        'listing': listing,
        'photos': photos,
        'reviews': reviews,
        'avg_rating': avg_rating,
        'avg_rating_rounded': round(avg_rating) if avg_rating else 0,
        'existing_conversation': existing_conversation,
        'review_form': review_form,
        'already_reviewed': already_reviewed,
        'can_review': can_review,
    })


@login_required
def listing_create(request):
    if request.method == 'POST':
        form = ListingForm(request.POST)
        photo_form = PhotoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            listing = form.save(commit=False)
            listing.owner = request.user
            listing.status = 'Actif'
            listing.save()

            images = request.FILES.getlist('images')
            if not images:
                messages.error(request, 'Veuillez uploader au moins une photo.')
                listing.delete()
            elif len(images) > 5:
                messages.error(request, 'Maximum 5 photos autorisées.')
                listing.delete()
            else:
                for i, img in enumerate(images):
                    Photo.objects.create(listing=listing, image=img, order=i)
                messages.success(request, 'Annonce publiée avec succès !')
                return redirect('listings:detail', pk=listing.pk)
    else:
        form = ListingForm()
        photo_form = PhotoUploadForm()

    return render(request, 'listings/create.html', {
        'form': form,
        'photo_form': photo_form,
    })


@login_required
def listing_edit(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    if listing.owner != request.user:
        return HttpResponseForbidden("Vous n'êtes pas autorisé à modifier cette annonce.")

    if request.method == 'POST':
        form = ListingForm(request.POST, instance=listing)
        if form.is_valid():
            form.save()
            images = request.FILES.getlist('images')
            if images:
                if len(images) > 5:
                    messages.error(request, 'Maximum 5 photos autorisées.')
                else:
                    listing.photos.all().delete()
                    for i, img in enumerate(images):
                        Photo.objects.create(listing=listing, image=img, order=i)
            messages.success(request, 'Annonce mise à jour avec succès.')
            return redirect('listings:detail', pk=listing.pk)
    else:
        form = ListingForm(instance=listing)

    return render(request, 'listings/edit.html', {
        'form': form,
        'listing': listing,
    })


@login_required
def listing_delete(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    if listing.owner != request.user:
        return HttpResponseForbidden("Vous n'êtes pas autorisé à supprimer cette annonce.")

    if request.method == 'POST':
        listing.delete()
        messages.success(request, 'Annonce supprimée.')
        return redirect('accounts:profile')

    return render(request, 'listings/delete_confirm.html', {'listing': listing})


@login_required
def listing_mark_sold(request, pk):
    listing = get_object_or_404(Listing, pk=pk)
    if listing.owner != request.user:
        return HttpResponseForbidden()
    listing.mark_as_sold()
    messages.success(request, f'"{listing.title}" marquée comme vendue.')
    return redirect('accounts:profile')