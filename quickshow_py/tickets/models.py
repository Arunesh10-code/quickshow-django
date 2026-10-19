from django.conf import settings
from django.db import models
from django.utils import timezone

HOLD_MINUTES = 10  # seats stay reserved this long while the user pays


class Movie(models.Model):
    title = models.CharField(max_length=200)
    overview = models.TextField(blank=True)
    poster_url = models.URLField(max_length=500)
    backdrop_url = models.URLField(max_length=500, blank=True)
    genres = models.CharField(max_length=200, help_text='Comma separated, e.g. Action, Drama')
    language = models.CharField(max_length=50, default='Tamil')
    runtime = models.PositiveIntegerField(default=120, help_text='Minutes')
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=7.0)
    release_date = models.DateField(null=True, blank=True)

    def __str__(self):
        return self.title

    def genre_list(self):
        return [g.strip() for g in self.genres.split(',') if g.strip()]

    @property
    def runtime_text(self):
        return f'{self.runtime // 60}h {self.runtime % 60}m'


class Show(models.Model):
    movie = models.ForeignKey(Movie, on_delete=models.CASCADE, related_name='shows')
    show_time = models.DateTimeField()
    price = models.PositiveIntegerField(default=150, help_text='Price per seat in rupees')

    class Meta:
        ordering = ['show_time']

    def __str__(self):
        return f'{self.movie.title} - {timezone.localtime(self.show_time):%d %b %I:%M %p}'

    def taken_seats(self):
        return set(self.booked_seats.values_list('seat', flat=True))


class Booking(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='bookings')
    show = models.ForeignKey(Show, on_delete=models.CASCADE, related_name='bookings')
    amount = models.PositiveIntegerField()
    is_paid = models.BooleanField(default=False)
    expires_at = models.DateTimeField(null=True, blank=True)  # only for unpaid bookings
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return f'Booking #{self.pk} by {self.user}'

    @property
    def seat_list(self):
        return sorted(s.seat for s in self.seats.all())

    @property
    def seconds_left(self):
        if self.is_paid or not self.expires_at:
            return 0
        return max(0, int((self.expires_at - timezone.now()).total_seconds()))


class BookedSeat(models.Model):
    """One row per seat. The unique constraint makes double booking impossible."""
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='seats')
    show = models.ForeignKey(Show, on_delete=models.CASCADE, related_name='booked_seats')
    seat = models.CharField(max_length=4)

    class Meta:
        unique_together = ('show', 'seat')

    def __str__(self):
        return f'{self.seat} ({self.show_id})'


def release_expired_bookings():
    """Delete unpaid bookings whose hold is over. Their seats become free automatically."""
    Booking.objects.filter(is_paid=False, expires_at__lt=timezone.now()).delete()
