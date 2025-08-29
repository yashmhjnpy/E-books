#models.py:- 
from django.db import models

class CustomUser(models.Model):
    username = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    password = models.CharField(max_length=120)
    full_name = models.CharField(max_length=100, blank=True, null=True)
    phone = models.CharField(max_length=15, blank=True, null=True)
    bio = models.TextField(blank=True, null=True)
    profile_image = models.ImageField(upload_to='profile_image/', default='profile_images/default.jpg')

    def __str__(self):
        return self.username

class PopularBook(models.Model):
    CATEGORY_CHOICES = [
        ('business', 'Business'),
        ('technology', 'Technology'),
        ('romantic', 'Romantic'),
        ('adventure', 'Adventure'),
        ('fictional', 'Fictional'),
    ]
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    price = models.DecimalField(max_digits=6, decimal_places=2)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    cover_image = models.ImageField(upload_to='popular_books/')

    def __str__(self):
        return self.title

class Book(models.Model):
    title = models.CharField(max_length=200)
    author = models.CharField(max_length=100)
    image = models.ImageField(upload_to='book_images/')
    price = models.DecimalField(max_digits=6, decimal_places=2)

    def __str__(self):
        return self.title

class BestSellingBook(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    description = models.TextField()
    price = models.DecimalField(max_digits=6, decimal_places=2)
    category = models.CharField(max_length=100)
    image = models.ImageField(upload_to='best_selling/')

    def __str__(self):
        return self.title

class OfferBook(models.Model):
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    original_price = models.DecimalField(max_digits=6, decimal_places=2)
    discount_price = models.DecimalField(max_digits=6, decimal_places=2)
    image = models.ImageField(upload_to='offer_books/')

    def __str__(self):
        return self.title
from django.db import models
from .models import CustomUser, Book, PopularBook, OfferBook, BestSellingBook

BOOK_TYPE_CHOICES = [
    ("book", "Book"),
    ("popular", "PopularBook"),
    ("offerbook", "OfferBook"),
    ("bestselling", "BestSellingBook"),
]

class CartItem(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    book_type = models.CharField(max_length=20, choices=BOOK_TYPE_CHOICES)
    book_id = models.PositiveIntegerField()
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255, blank=True, null=True)
    price = models.DecimalField(max_digits=10, decimal_places=2)
    image = models.ImageField(upload_to="cart_items/")
    quantity = models.PositiveIntegerField(default=1)

    def __str__(self):
        return f"{self.title} ({self.quantity})"

    def total_price(self):
        return self.price * self.quantity



class BookRequest(models.Model):
    user_name = models.CharField(max_length=100)
    email = models.EmailField()  # 
    mobile = models.CharField(max_length=15)
    isbn13 = models.CharField(max_length=13)
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255)
    quantity = models.PositiveIntegerField()
    submitted_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} by {self.author}"

from django.db import models

class Address(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    full_name = models.CharField(max_length=150, blank=True, null=True)   # Add Name
    email = models.EmailField(blank=True, null=True)                # Add Email
    building = models.CharField(max_length=255, blank=True, null=True)  # ✅ New Building Field
    address_line = models.TextField(max_length=255, blank=True, null=True)
    city = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    postal_code = models.CharField(max_length=20, blank=True, null=True)
    country = models.CharField(max_length=100, null=True)
    landmark = models.CharField(max_length=255, blank=True, null=True)
    alternate_phone = models.CharField(max_length=15, blank=True, null=True)

    def __str__(self):
        return f"{self.full_name or self.get_full_name()} - {self.city} - {self.building}, {self.address_line}, {self.city}"


class Wishlist(models.Model):
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    book_type = models.CharField(max_length=20, choices=BOOK_TYPE_CHOICES)
    book_id = models.PositiveIntegerField()
    title = models.CharField(max_length=255)
    author = models.CharField(max_length=255, blank=True, null=True)
    image = models.URLField(blank=True,null=True)

    def __str__(self):
        return f"{self.title} in {self.user.username}'s wishlist"


    # models.py
# models.py
from django.db import models
from django.conf import settings

class Payment(models.Model):
    PAYMENT_METHODS = [
        ('COD', 'Cash on Delivery'),
        ('RAZORPAY', 'Razorpay'),
    ]

    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE)
    address = models.ForeignKey('Address', on_delete=models.CASCADE)
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=20, choices=PAYMENT_METHODS)
    status = models.CharField(max_length=20, default="Pending")  # Pending, Success, Failed
    
    razorpay_order_id = models.CharField(max_length=100, blank=True, null=True)  
    razorpay_payment_id = models.CharField(max_length=100, blank=True, null=True)
    razorpay_signature = models.CharField(max_length=255, blank=True, null=True) 

    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.email} - {self.method} - {self.amount}"
