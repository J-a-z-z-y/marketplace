from django.db import models
from django.conf import settings
from django.urls import reverse


class Category(models.Model):
    """Product/service category."""
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    icon = models.CharField(max_length=50, default='bi-tag')

    class Meta:
        verbose_name_plural = 'Categories'
        ordering = ['name']

    def get_listing_count(self):
        return self.listings.filter(status='Actif').count()

    def __str__(self):
        return self.name


class Listing(models.Model):
    """A marketplace listing/advertisement."""
    STATUS_CHOICES = [
        ('Actif', 'Actif'),
        ('Vendu', 'Vendu'),
        ('Archivé', 'Archivé'),
    ]

    owner = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
                               related_name='listings')
    title = models.CharField(max_length=200)
    description = models.TextField()
    price = models.DecimalField(max_digits=10, decimal_places=2)
    category = models.ForeignKey(Category, on_delete=models.SET_NULL, null=True,
                                  related_name='listings')
    city = models.CharField(max_length=100)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='Actif')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ['-created_at']

    def get_main_photo(self):
        return self.photos.order_by('order').first()

    def is_owner(self, user):
        return self.owner == user

    def mark_as_sold(self):
        self.status = 'Vendu'
        self.save()

    def get_absolute_url(self):
        return reverse('listings:detail', kwargs={'pk': self.pk})

    def __str__(self):
        return self.title


class Photo(models.Model):
    """Photo associated with a listing."""
    listing = models.ForeignKey(Listing, on_delete=models.CASCADE, related_name='photos')
    image = models.ImageField(upload_to='listings/')
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ['order']

    def get_url(self):
        return self.image.url

    def __str__(self):
        return f"Photo {self.order} - {self.listing.title}"