# admin.py:- 
from django.contrib import admin
from .models import *
# Register your models here.
admin.site.register(CustomUser)
from .models import Book

admin.site.register(Book)
 
from .models import BestSellingBook

admin.site.register(BestSellingBook)

@admin.register(PopularBook)
class PopularBookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'price', 'category')
    list_filter = ('category',)

from .models import OfferBook

@admin.register(OfferBook)
class OfferBookAdmin(admin.ModelAdmin):
    list_display = ('title', 'author', 'original_price', 'discount_price')

from django.contrib import admin
from .models import BookRequest,CartItem,Address,Wishlist,Payment

admin.site.register(BookRequest)

admin.site.register(CartItem)

admin.site.register(Address)

admin.site.register(Wishlist)

admin.site.register(Payment)


