"""
Seed script to populate the marketplace with demo data.
Run with: python seed_data.py
Make sure your virtual environment is active and the server is NOT running.
"""
import os
import sys
import django
import random
from datetime import timedelta
from django.utils import timezone

# Setup Django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'marketplace.settings')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
django.setup()

from django.contrib.auth import get_user_model
from listings.models import Category, Listing
from reviews.models import Review
from messaging.models import Conversation, ConversationParticipant, Message

User = get_user_model()

print("🌱 Démarrage du seeding...")

# ── Categories ────────────────────────────────────────────────
CATEGORIES = [
    ('Électronique',    'electronique',    'bi-phone'),
    ('Vêtements',       'vetements',       'bi-bag'),
    ('Immobilier',      'immobilier',      'bi-house'),
    ('Voitures',        'voitures',        'bi-car-front'),
    ('Meubles',         'meubles',         'bi-lamp'),
    ('Sport & Loisirs', 'sport-loisirs',   'bi-bicycle'),
    ('Informatique',    'informatique',    'bi-laptop'),
    ('Livres',          'livres',          'bi-book'),
]

for name, slug, icon in CATEGORIES:
    cat, created = Category.objects.get_or_create(slug=slug, defaults={'name': name, 'icon': icon})
    if created:
        print(f"  ✅ Catégorie: {name}")

categories = list(Category.objects.all())

# ── Users ─────────────────────────────────────────────────────
USERS = [
    ('Ahmed',   'Benali',    'ahmed@example.com',   'password123'),
    ('Fatima',  'Zahra',     'fatima@example.com',  'password123'),
    ('Youssef', 'El Idrissi','youssef@example.com', 'password123'),
    ('Sara',    'Moussaoui', 'sara@example.com',    'password123'),
    ('Karim',   'Tazi',      'karim@example.com',   'password123'),
]

users = []
for first, last, email, password in USERS:
    if not User.objects.filter(email=email).exists():
        u = User.objects.create_user(
            username=email,
            email=email,
            password=password,
            first_name=first,
            last_name=last,
        )
        users.append(u)
        print(f"  ✅ Utilisateur: {first} {last}")
    else:
        users.append(User.objects.get(email=email))

# ── Listings ──────────────────────────────────────────────────
LISTINGS = [
    # title, description, price, category_slug, city, status
    ("iPhone 14 Pro Max 256GB", "Excellent état, avec boîte et accessoires. Vendu car j'ai changé de marque.", 8500, 'electronique', 'Casablanca', 'Actif'),
    ("Samsung Galaxy S23", "Téléphone en très bon état, 128GB, couleur noir.", 5500, 'electronique', 'Rabat', 'Actif'),
    ("Laptop HP Pavilion 15", "Core i7, 16GB RAM, 512GB SSD. Idéal pour le travail et les études.", 6200, 'informatique', 'Casablanca', 'Actif'),
    ("MacBook Air M2 2023", "Comme neuf, utilisé 3 mois. Garantie Apple encore valable.", 14500, 'informatique', 'Marrakech', 'Actif'),
    ("Veste en cuir homme", "Taille L, couleur marron, peu portée. Marque Zara.", 350, 'vetements', 'Casablanca', 'Actif'),
    ("Robe de soirée", "Magnifique robe taille M, portée une seule fois pour un mariage.", 450, 'vetements', 'Rabat', 'Actif'),
    ("Canapé 3 places", "Canapé en tissu gris, très confortable. Déménagement oblige.", 1800, 'meubles', 'Casablanca', 'Actif'),
    ("Table à manger + 6 chaises", "Ensemble en bois massif, excellent état.", 3500, 'meubles', 'Fès', 'Actif'),
    ("Vélo de montagne VTT", "21 vitesses, cadre aluminium. Peu utilisé, parfait état.", 1200, 'sport-loisirs', 'Casablanca', 'Actif'),
    ("Tapis de yoga + accessoires", "Kit complet yoga : tapis, blocs, sangle. Neuf.", 280, 'sport-loisirs', 'Rabat', 'Actif'),
    ("Appartement F3 à louer", "Appartement 80m², 2 chambres, salon, cuisine équipée. Quartier Maarif.", 5500, 'immobilier', 'Casablanca', 'Actif'),
    ("Studio meublé centre-ville", "Studio entièrement meublé, 35m², idéal étudiant.", 2800, 'immobilier', 'Marrakech', 'Actif'),
    ("Dacia Logan 2019", "75000 km, climatisée, bon état général. Premier propriétaire.", 78000, 'voitures', 'Casablanca', 'Actif'),
    ("Renault Clio 2021", "40000 km, essence, automatique. Entretien suivi.", 115000, 'voitures', 'Rabat', 'Vendu'),
    ("Collection livres Harry Potter", "7 tomes en français, très bon état. Idéal pour les fans.", 200, 'livres', 'Casablanca', 'Actif'),
    ("Cours de préparation IELTS", "Ensemble de livres et ressources pour préparer l'IELTS. Score 7.5 obtenu.", 150, 'livres', 'Fès', 'Actif'),
    ("PS5 + 2 manettes", "Console PlayStation 5 avec 2 manettes et 3 jeux. Parfait état.", 7500, 'electronique', 'Casablanca', 'Actif'),
    ("Airpods Pro 2ème génération", "Neufs, jamais ouverts, achetés à l'étranger.", 2200, 'electronique', 'Marrakech', 'Actif'),
]

created_listings = []
for title, desc, price, cat_slug, city, status in LISTINGS:
    try:
        cat = Category.objects.get(slug=cat_slug)
    except Category.DoesNotExist:
        cat = categories[0]
    owner = random.choice(users)
    if not Listing.objects.filter(title=title).exists():
        listing = Listing.objects.create(
            owner=owner,
            title=title,
            description=desc,
            price=price,
            category=cat,
            city=city,
            status=status,
        )
        created_listings.append(listing)
        print(f"  ✅ Annonce: {title[:40]}")
    else:
        created_listings.append(Listing.objects.get(title=title))

# ── Reviews ───────────────────────────────────────────────────
REVIEW_COMMENTS = [
    "Vendeur très sérieux, livraison rapide. Je recommande !",
    "Produit conforme à la description. Très satisfait.",
    "Communication facile, transaction sans problème.",
    "Article en parfait état comme annoncé. Merci !",
    "Bon vendeur, prix honnête. Je referai affaire.",
    "Rapide et efficace. Produit de qualité.",
    "Très bonne expérience, vendeur de confiance.",
]

review_pairs = set()
for _ in range(12):
    reviewer = random.choice(users)
    reviewed = random.choice([u for u in users if u != reviewer])
    pair = (reviewer.pk, reviewed.pk)
    if pair not in review_pairs:
        review_pairs.add(pair)
        if not Review.objects.filter(reviewer=reviewer, reviewed=reviewed).exists():
            Review.objects.create(
                reviewer=reviewer,
                reviewed=reviewed,
                rating=random.randint(3, 5),
                comment=random.choice(REVIEW_COMMENTS),
            )
            print(f"  ✅ Avis: {reviewer.first_name} → {reviewed.first_name}")

# ── Conversations & Messages ───────────────────────────────────
MESSAGES = [
    ("Bonjour, est-ce que l'article est toujours disponible ?", "Oui, toujours disponible !"),
    ("Quel est le dernier prix ?", "C'est mon dernier prix, je ne peux pas baisser davantage."),
    ("Possible de livrer à Rabat ?", "Je suis à Casablanca seulement, désolé."),
    ("Est-ce que vous avez la facture ?", "Oui, j'ai tous les documents."),
    ("Bonjour, j'aimerais voir l'article en vrai.", "Bien sûr, contactez-moi pour fixer un rendez-vous."),
]

for i in range(5):
    listing = random.choice(created_listings)
    buyer = random.choice([u for u in users if u != listing.owner])
    if not Conversation.objects.filter(listing=listing, participants__user=buyer).exists():
        conv = Conversation.objects.create(listing=listing)
        ConversationParticipant.objects.create(conversation=conv, user=buyer)
        ConversationParticipant.objects.create(conversation=conv, user=listing.owner)
        q, a = random.choice(MESSAGES)
        Message.objects.create(conversation=conv, sender=buyer, content=q)
        Message.objects.create(conversation=conv, sender=listing.owner, content=a, is_read=False)
        print(f"  ✅ Conversation: {buyer.first_name} → {listing.owner.first_name} ({listing.title[:25]})")

print("\n✅ Seeding terminé avec succès !")
print("─────────────────────────────────")
print(f"  {Category.objects.count()} catégories")
print(f"  {User.objects.count()} utilisateurs")
print(f"  {Listing.objects.count()} annonces")
print(f"  {Review.objects.count()} avis")
print(f"  {Conversation.objects.count()} conversations")
print(f"  {Message.objects.count()} messages")
print("\n  Mot de passe de tous les comptes demo: password123")
