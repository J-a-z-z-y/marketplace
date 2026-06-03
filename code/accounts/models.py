from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):
    """Custom user model extending AbstractUser."""
    email = models.EmailField(unique=True)
    photo = models.ImageField(upload_to='profiles/', blank=True, null=True)
    bio = models.TextField(blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['username']

    def get_average_rating(self):
        """Return the average rating received by this user."""
        reviews = self.reviews_received.all()
        if not reviews.exists():
            return None
        return round(reviews.aggregate(models.Avg('rating'))['rating__avg'], 1)

    def get_listings(self):
        """Return all listings published by this user."""
        return self.listings.all()

    def get_conversations(self):
        """Return all conversations this user participates in."""
        return self.conversations.all()

    def __str__(self):
        return self.email
