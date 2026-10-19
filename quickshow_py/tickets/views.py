from collections import OrderedDict
from datetime import timedelta

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from django.db import IntegrityError, transaction
from django.db.models import Sum
from django.shortcuts import get_object_or_404, redirect, render
from django.utils import timezone

from .models import HOLD_MINUTES, BookedSeat, Booking, Movie, Show, release_expired_bookings

ROWS = 'ABCDEFGH'
COLS = range(1, 11)
MAX_SEATS = 5
VALID_SEATS = {f'{r}{c}' for r in ROWS for c in COLS}


def home(request):
    release_expired_bookings()
    now = timezone.now()
    now_showing = Movie.objects.filter(shows__show_time__gte=now).distinct().order_by('-id')

    q = request.GET.get('q', '').strip()
    genre = request.GET.get('genre', '').strip()
    movies = now_showing
    if q:
        movies = movies.filter(title__icontains=q)
    if genre:
        movies = movies.filter(genres__icontains=genre)

    genres = sorted({g for m in now_showing for g in m.genre_list()})
    return render(request, 'home.html', {
        'movies': movies, 'hero': now_showing.first(), 'genres': genres, 'q': q, 'genre': genre,
    })


def movie_detail(request, pk):
    movie = get_object_or_404(Movie, pk=pk)
    days = OrderedDict()
    for show in movie.shows.filter(show_time__gte=timezone.now()):
        days.setdefault(timezone.localtime(show.show_time).date(), []).append(show)
    return render(request, 'movie_detail.html', {'movie': movie, 'days': list(days.items())})


@login_required
def seat_select(request, show_id):
    release_expired_bookings()
    show = get_object_or_404(Show.objects.select_related('movie'), pk=show_id)
    if show.show_time < timezone.now():
        messages.error(request, 'This show has already started.')
        return redirect('movie_detail', pk=show.movie_id)

    if request.method == 'POST':
        seats = [s for s in request.POST.get('seats', '').split(',') if s]
        if not seats:
            messages.error(request, 'Select at least one seat.')
        elif len(set(seats)) != len(seats) or not set(seats) <= VALID_SEATS:
            messages.error(request, 'Invalid seat selection.')
        elif len(seats) > MAX_SEATS:
            messages.error(request, f'You can book up to {MAX_SEATS} seats at a time.')
        else:
            try:
                with transaction.atomic():
                    booking = Booking.objects.create(
                        user=request.user, show=show, amount=show.price * len(seats),
                        expires_at=timezone.now() + timedelta(minutes=HOLD_MINUTES),
                    )
                    # unique (show, seat) fails here if someone else grabbed a seat first
                    BookedSeat.objects.bulk_create(
                        [BookedSeat(booking=booking, show=show, seat=s) for s in seats]
                    )
                return redirect('checkout', booking_id=booking.pk)
            except IntegrityError:
                messages.error(request, 'Some seats were just taken. Please pick different seats.')

    taken = show.taken_seats()
    rows = [
        {'label': r, 'seats': [{'id': f'{r}{c}', 'col': c, 'taken': f'{r}{c}' in taken} for c in COLS]}
        for r in ROWS
    ]
    return render(request, 'seats.html', {'show': show, 'rows': rows, 'max_seats': MAX_SEATS})


@login_required
def checkout(request, booking_id):
    release_expired_bookings()
    booking = (Booking.objects.select_related('show__movie')
               .filter(pk=booking_id, user=request.user).first())
    if not booking:
        messages.error(request, 'Your 10 minute seat hold has ended. Please select seats again.')
        return redirect('home')

    if request.method == 'POST' and not booking.is_paid:
        action = request.POST.get('action')
        if action == 'pay':  # demo payment: plug Razorpay / Stripe here later
            booking.is_paid = True
            booking.expires_at = None
            booking.save()
            messages.success(request, 'Payment done. Your tickets are booked!')
            return redirect('my_bookings')
        if action == 'cancel':
            show_id = booking.show_id
            booking.delete()
            return redirect('seat_select', show_id=show_id)

    return render(request, 'checkout.html', {'booking': booking})


@login_required
def my_bookings(request):
    release_expired_bookings()
    bookings = request.user.bookings.select_related('show__movie').prefetch_related('seats')
    return render(request, 'my_bookings.html', {'bookings': bookings})


def register(request):
    form = UserCreationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, f'Welcome, {user.username}!')
        return redirect('home')
    return render(request, 'registration/register.html', {'form': form})


@user_passes_test(lambda u: u.is_active and u.is_staff, login_url='login')
def dashboard(request):
    paid = Booking.objects.filter(is_paid=True)
    stats = [
        ('Revenue', f"₹{paid.aggregate(t=Sum('amount'))['t'] or 0}"),
        ('Paid bookings', paid.count()),
        ('Movies', Movie.objects.count()),
        ('Upcoming shows', Show.objects.filter(show_time__gte=timezone.now()).count()),
        ('Users', User.objects.filter(is_staff=False).count()),
    ]
    recent = paid.select_related('user', 'show__movie').prefetch_related('seats')[:20]
    return render(request, 'dashboard.html', {'stats': stats, 'recent': recent})
