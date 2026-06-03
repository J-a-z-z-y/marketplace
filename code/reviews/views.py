from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth import get_user_model
from .models import Review
from .forms import ReviewForm

User = get_user_model()


@login_required
def leave_review(request, user_pk):
    """Leave a review for a seller."""
    reviewed_user = get_object_or_404(User, pk=user_pk)

    if reviewed_user == request.user:
        messages.error(request, "Vous ne pouvez pas vous noter vous-même.")
        return redirect('accounts:public_profile', pk=user_pk)

    existing = Review.objects.filter(reviewer=request.user, reviewed=reviewed_user).first()
    if existing:
        messages.info(request, "Vous avez déjà laissé un avis pour cet utilisateur.")
        return redirect('accounts:public_profile', pk=user_pk)

    if request.method == 'POST':
        form = ReviewForm(request.POST)
        if form.is_valid():
            review = form.save(commit=False)
            review.reviewer = request.user
            review.reviewed = reviewed_user
            review.save()
            messages.success(request, 'Avis publié avec succès !')
            return redirect('accounts:public_profile', pk=user_pk)
    else:
        form = ReviewForm()

    return render(request, 'reviews/leave_review.html', {
        'form': form,
        'reviewed_user': reviewed_user,
    })
