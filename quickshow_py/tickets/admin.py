from django.contrib import admin

from .models import BookedSeat, Booking, Movie, Show


@admin.register(Movie)
class MovieAdmin(admin.ModelAdmin):
    list_display = ('title', 'genres', 'language', 'rating', 'release_date')
    search_fields = ('title',)


@admin.register(Show)
class ShowAdmin(admin.ModelAdmin):
    list_display = ('movie', 'show_time', 'price')
    list_filter = ('movie',)
    date_hierarchy = 'show_time'


class BookedSeatInline(admin.TabularInline):
    model = BookedSeat
    extra = 0


@admin.register(Booking)
class BookingAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'show', 'amount', 'is_paid', 'created_at')
    list_filter = ('is_paid',)
    inlines = [BookedSeatInline]
