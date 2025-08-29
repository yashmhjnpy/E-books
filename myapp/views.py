#views.py:- 
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib import messages
from .models import CustomUser, Book, PopularBook, BestSellingBook, OfferBook,BookRequest

from django.contrib.auth.decorators import login_required
def register(request):
    if request.method == "POST":
        username  = request.POST["username"]
        email     = request.POST["email"]
        password1 = request.POST["password1"]
        password2 = request.POST["password2"]

        if password1 != password2:
            messages.error(request, "Passwords do not match.")
            return redirect("login")        

        if CustomUser.objects.filter(email=email).exists():
            messages.error(request, "Email already exists.")
            return redirect("login")

        user = CustomUser.objects.create(
            username=username,
            email=email,
            password=password1
        )
        request.session["email"] = user.email     
        messages.success(request, "Registration successful! Welcome aboard 🎉")
        return redirect("index")               

    return render(request, "login.html")

def login(request):
    if request.method == "POST":
        email = request.POST['email']
        password = request.POST['password']

        try:
            u = CustomUser.objects.get(email=email)
            if password == u.password:
                request.session['email'] = u.email
                return redirect('index')
            else:
                return render(request, "login.html", {'msg': 'Invalid password'})
        except CustomUser.DoesNotExist:
            return render(request, "login.html", {'msg': 'Invalid email'})

    return render(request, "login.html")

def logout(request):
    request.session.flush()
    return redirect('login')


def profile_router(request):
    if 'email' not in request.session:
        return redirect('login')
    return redirect('view_profile')

def create_profile(request):
    return redirect('edit_profile')

def view_profile(request):
    if 'email' not in request.session:
        return redirect('login')

    current_user = CustomUser.objects.get(email=request.session['email'])
    return render(request, 'profile_view.html', {'u': current_user})

def edit_profile(request):
    if 'email' not in request.session:
        return redirect('login')

    current_user = CustomUser.objects.get(email=request.session['email'])

    if request.method == 'POST':
        current_user.full_name = request.POST.get('full_name')
        current_user.phone = request.POST.get('phone')
        current_user.bio = request.POST.get('bio')
        if request.FILES.get('profile_image'):
            current_user.profile_image = request.FILES['profile_image']
        current_user.save()
        return redirect('view_profile')

    return render(request, 'profile_form.html', {'u': current_user})

# -------------------- Shop & Cart Views -------------------- #
def index(request):
    books_by_category = {
        'all': PopularBook.objects.all(),
        'business': PopularBook.objects.filter(category='business'),
        'technology': PopularBook.objects.filter(category='technology'),
        'romantic': PopularBook.objects.filter(category='romantic'),
        'adventure': PopularBook.objects.filter(category='adventure'),
        'fictional': PopularBook.objects.filter(category='fictional'),
    }

    books = Book.objects.all()
    bookeselling = BestSellingBook.objects.all()
    offerbooks = OfferBook.objects.all()
    bookRequest = BookRequest.objects.all()

    # ✅ compute cart totals from CartItem model, not session
    cart_count = 0
    cart_total = 0
    if "email" in request.session:
        try:
            current_user = CustomUser.objects.get(email=request.session["email"])
            cart_items = CartItem.objects.filter(user=current_user)
            cart_count = sum(item.quantity for item in cart_items)
            cart_total = sum(item.total_price() for item in cart_items)  # assumes CartItem has total_price()
        except CustomUser.DoesNotExist:
            pass

    return render(request, 'index.html', {
        'books_by_category': books_by_category,
        'books': books,
        'bookeselling': bookeselling,
        'offerbooks': offerbooks,
        'cart_count': cart_count,
        'cart_total': cart_total,
        'bookRequest': bookRequest,
    })

from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from .models import Book, PopularBook, BestSellingBook, OfferBook, BookRequest, CartItem, Wishlist


def get_book_and_data(book_type, book_id):
    if book_type == 'book':
        book = get_object_or_404(Book, id=book_id)
        return book, book.title, book.author, book.price, book.image.url
    elif book_type == 'popular':
        book = get_object_or_404(PopularBook, id=book_id)
        return book, book.title, book.author, book.price, book.cover_image.url
    elif book_type == 'offerbook':
        book = get_object_or_404(OfferBook, id=book_id)
        return book, book.title, book.author, book.discount_price, book.image.url
    elif book_type == 'bestselling':
        book = get_object_or_404(BestSellingBook, id=book_id)
        return book, book.title, book.author, book.price, book.image.url
    return None, None, None, None, None
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import Book, PopularBook, OfferBook, BestSellingBook, CartItem, Wishlist, CustomUser


# -------------------- CART --------------------

@login_required
def add_to_cart(request, book_type, book_id):
    # Resolve book
    if book_type == 'book':
        book = get_object_or_404(Book, id=book_id)
    elif book_type == 'popular':
        book = get_object_or_404(PopularBook, id=book_id)
    elif book_type == 'offerbook':
        book = get_object_or_404(OfferBook, id=book_id)
    elif book_type == 'bestselling':
        book = get_object_or_404(BestSellingBook, id=book_id)
    else:
        messages.error(request, "Invalid book type.")
        return redirect("index")

    custom_user = CustomUser.objects.get(email=request.session['email'])
    cart_item, created = CartItem.objects.get_or_create(
        user=custom_user,
        book_id=book.id,
        book_type=book_type,
        defaults={
            "title": book.title,
            "author": getattr(book, "author", ""),
            "price": getattr(book, "price", 0),
            "image": book.image.name if hasattr(book, "image") else "",
            "quantity": 1,
        }
    )

    if not created:
        cart_item.quantity += 1
        cart_item.save()

    messages.success(request, f"{book.title} added to cart!")
    return redirect("cart_page")


@login_required
def cart_page(request):
    custom_user = CustomUser.objects.get(email=request.session['email'])
    cart_items = CartItem.objects.filter(user=custom_user)

    total_price = sum(item.total_price() for item in cart_items)
    total_quantity = sum(item.quantity for item in cart_items)

    return render(request, "cart.html", {
        "cart": cart_items,
        "total_price": total_price,
        "total_quantity": total_quantity,
    })
    
from django.views.decorators.http import require_POST
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.urls import reverse
from .models import CartItem, CustomUser

# NOTE: not using @login_required to avoid 302 redirects in AJAX;
# we validate session explicitly and return 401 JSON if missing.
from django.views.decorators.http import require_POST

@require_POST
def update_quantity(request, book_key):
    # Auth by session (your project uses CustomUser + session['email'])
    if 'email' not in request.session:
        return JsonResponse({"redirect": reverse("login")}, status=401)

    action = request.POST.get("action")
    try:
        book_type, book_id = book_key.split("_")
    except ValueError:
        return JsonResponse({"error": "Invalid book key."}, status=400)

    custom_user = get_object_or_404(CustomUser, email=request.session['email'])
    cart_item = get_object_or_404(
        CartItem,
        user=custom_user,
        book_type=book_type,
        book_id=int(book_id)
    )

    if action == "increase":
        cart_item.quantity += 1
    elif action == "decrease":
        if cart_item.quantity > 1:
            cart_item.quantity -= 1
        # else keep at 1 (no delete here)
    else:
        return JsonResponse({"error": "Invalid action."}, status=400)

    cart_item.save()

    # Recalculate totals
    cart_items = CartItem.objects.filter(user=custom_user)
    total_price = sum(ci.total_price() for ci in cart_items)
    total_quantity = sum(ci.quantity for ci in cart_items)

    return JsonResponse({
        "quantity": cart_item.quantity,
        "item_total": float(cart_item.total_price()),
        "total_price": float(total_price),
        "total_quantity": total_quantity,
    })
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.shortcuts import get_object_or_404

@login_required
def remove_from_cart_ajax(request, book_key):
    if request.method == "POST":
        book_type, book_id = book_key.split("_")
        custom_user = CustomUser.objects.get(email=request.session['email'])
        try:
            cart_item = CartItem.objects.get(user=custom_user, book_type=book_type, book_id=book_id)
            cart_item.delete()

            # Recalculate totals after removal
            cart_items = CartItem.objects.filter(user=custom_user)
            total_price = sum(item.get_total_price() for item in cart_items)  # assumes you have get_total_price() in model
            total_quantity = sum(item.quantity for item in cart_items)

            return JsonResponse({
                "success": True,
                "total_price": total_price,
                "total_quantity": total_quantity
            })
        except CartItem.DoesNotExist:
            return JsonResponse({"success": False, "error": "Item not found"})
    return JsonResponse({"success": False, "error": "Invalid request"})
# views.py
from django.shortcuts import render, get_object_or_404, redirect
from django.http import JsonResponse
from django.urls import reverse
from django.views.decorators.http import require_POST
from .models import Wishlist, CustomUser

def _current_user(request):
    """Use your session-based auth (no django.contrib.auth login)."""
    email = request.session.get('email')
    if not email:
        return None
    return get_object_or_404(CustomUser, email=email)

def wishlist_view(request):
    user = _current_user(request)
    if not user:
        return redirect('login')
    wishlist = Wishlist.objects.filter(user=user).order_by('-id')
    return render(request, "wishlist.html", {"wishlist": wishlist})

@require_POST
def add_to_wishlist(request):
    user = _current_user(request)
    if not user:
        # for AJAX, return a JSON redirect instead of 302 HTML
        return JsonResponse({"success": False, "redirect": reverse("login")}, status=401)

    book_type = request.POST.get("book_type")
    book_id   = request.POST.get("book_id")
    title     = request.POST.get("title", "").strip()
    author    = request.POST.get("author", "").strip()
    image     = request.POST.get("image", "").strip()

    if not (book_type and book_id and title):
        return JsonResponse({"success": False, "error": "Missing required fields."}, status=400)

    obj, created = Wishlist.objects.get_or_create(
        user=user,
        book_type=book_type,
        book_id=book_id,
        defaults={"title": title, "author": author, "image": image},
    )

    # If it already exists, still return success but mark already=true
    return JsonResponse({"success": True, "already": (not created)})

def remove_from_wishlist(request, pk):
    user = _current_user(request)
    if not user:
        return redirect('login')
    item = get_object_or_404(Wishlist, id=pk, user=user)
    item.delete()
    return redirect('wishlist')



from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import BookRequest
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.mail import send_mail
from django.contrib.auth.decorators import login_required
from .models import BookRequest

@csrf_exempt
@login_required
def request_book_section(request):
    if request.method == 'POST':
        user_name = request.POST.get('user_name')
        email = request.POST.get('email')  # Added
        mobile = request.POST.get('mobile')
        isbn13 = request.POST.get('isbn13')
        title = request.POST.get('title')
        author = request.POST.get('author')
        quantity = request.POST.get('quantity')

        BookRequest.objects.create(
            user_name=user_name,
            email=email,  # Added
            mobile=mobile,
            isbn13=isbn13,
            title=title,
            author=author,
            quantity=quantity
        )

        # Send confirmation email
        send_mail(
            subject='📚 Book Request Received',
            message=f'Hi {user_name},\n\nWe have received your request for "{title}" by {author} (Qty: {quantity}). Our team will process it shortly.\n\nThank you!',
            from_email='noreply@yourdomain.com',
            recipient_list=[email],
            fail_silently=True  # Set to False in production to catch errors
        )

        return JsonResponse({'success': True})
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})




from .models import Address, CustomUser, CartItem # import Cart for order summary

def address_list(request):
    if 'email' not in request.session:  # check login via session
        return redirect('login')

    current_user = CustomUser.objects.get(email=request.session['email'])
    addresses = Address.objects.filter(user=current_user)

    if request.method == "POST":
        full_name = request.POST.get("full_name") or current_user.username
        email = request.POST.get("email") or current_user.email
        building = request.POST.get("building")
        address_line = request.POST.get("address_line")
        city = request.POST.get("city")
        state = request.POST.get("state")
        postal_code = request.POST.get("postal_code")  # ✅ renamed
        country = request.POST.get("country")
        landmark = request.POST.get("landmark")
        alternate_phone = request.POST.get("alternate_phone")  # ✅ renamed

        # Save Address
        Address.objects.create(
            user=current_user,
            full_name=full_name,
            email=email,
            building=building,
            address_line=address_line,
            city=city,
            state=state,
            postal_code=postal_code,
            country=country,
            landmark=landmark,
            alternate_phone=alternate_phone,
        )

        messages.success(request, "Address saved successfully ✅")
        return redirect("order_summary")  # redirect to summary after save

    return render(request, "address.html", {"addresses": addresses})
# views.py
from django.shortcuts import render, redirect
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.conf import settings
from .models import Address, CartItem, Payment, CustomUser
import razorpay

# Razorpay Client
razorpay_client = razorpay.Client(auth=(settings.RAZORPAY_KEY_ID, settings.RAZORPAY_KEY_SECRET))

@login_required
def order_summary(request):
    if 'email' not in request.session:
        return redirect('login')

    current_user = CustomUser.objects.get(email=request.session['email'])
    cart_items = CartItem.objects.filter(user=current_user)
    address = Address.objects.filter(user=current_user).last()  # last saved address
    total_price = sum(item.total_price() for item in cart_items)

    return render(request, "order_summary.html", {
        "cart_items": cart_items,
        "address": address,
        "total_price": total_price
    })


@login_required
def payment_options(request):
    if 'email' not in request.session:
        return redirect('login')
    current_user = CustomUser.objects.get(email=request.session['email'])
    address = Address.objects.filter(user=current_user).last()
    cart_items = CartItem.objects.filter(user=current_user)
    total_price = sum(item.total_price() for item in cart_items)

    return render(request, "payment_options.html", {
        "address": address,
        "total_price": total_price
    })


@login_required
def process_payment(request):
    if request.method == "POST":
        method = request.POST.get("payment_method")
        current_user = CustomUser.objects.get(email=request.session['email'])
        address = Address.objects.filter(user=current_user).last()
        cart_items = CartItem.objects.filter(user=current_user)
        total_price = sum(item.total_price() for item in cart_items)

        if method == "COD":
            # ✅ Save COD order in DB
            payment = Payment.objects.create(
                user=current_user,
                address=address,
                amount=total_price,
                method="COD",
                status="Success"
            )
            return render(request, "payment_success.html", {
                "message": "Order placed successfully with Cash on Delivery 🚚",
                "method": payment.method
            })

        elif method == "RAZORPAY":
            # ✅ Create Razorpay Order
            payment_order = razorpay_client.order.create(dict(
                amount=int(total_price * 100),  # Razorpay uses paise
                currency="INR",
                payment_capture=1
            ))
            order_id = payment_order['id']

            # Save in DB with Pending status
            payment = Payment.objects.create(
                user=current_user,
                address=address,
                amount=total_price,
                method="RAZORPAY",
                status="Pending",
                razorpay_order_id=order_id
            )

            return render(request, "razorpay_payment.html", {
                "order_id": order_id,
                "amount": int(total_price),
                "razorpay_key": settings.RAZORPAY_KEY_ID,
                "payment_id": payment.id
            })

    return redirect("payment_options")
