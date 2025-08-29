# urls.py
from django.urls import path
from . import views
from .views import request_book_section
from django.shortcuts import render

urlpatterns = [
    path('', views.index, name='index'),
    path('login/', views.login, name='login'),
    path('register/', views.register, name='register'),
    path('logout/', views.logout, name='logout'),
    path('profile/', views.profile_router, name='profile'),
    path('profile/view/', views.view_profile, name='view_profile'),
    path('profile/edit/', views.edit_profile, name='edit_profile'),
    path('add-to-cart/<str:book_type>/<int:book_id>/', views.add_to_cart, name='add_to_cart'),
    path('cart/', views.cart_page, name='cart_page'),
    path("update-quantity/<str:book_key>/", views.update_quantity, name="update_quantity"),
    path('request-book-section/', request_book_section, name='request_book_section'),
    path("addresses/", views.address_list, name="address_list"),
    path("order_summary/", views.order_summary, name="order_summary"),
    path("cart/remove-ajax/<str:book_key>/", views.remove_from_cart_ajax, name="remove_from_cart_ajax"),
    path("wishlist/", views.wishlist_view, name="wishlist"),
    path("wishlist/add/", views.add_to_wishlist, name="add_to_wishlist"),
    path("wishlist/remove/<int:pk>/", views.remove_from_wishlist, name="remove_from_wishlist"),
    path("payment-options/", views.payment_options, name="payment_options"),
    path("process-payment/", views.process_payment, name="process_payment"),
    path("payment-success/", lambda request: render(request, "payment_success.html", {"message": "Order placed!"}), name="payment_success"),
]


