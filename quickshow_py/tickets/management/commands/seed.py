from datetime import timedelta

from django.contrib.auth import get_user_model
from django.core.management.base import BaseCommand
from django.utils import timezone

from tickets.models import Movie, Show

SAMPLE = [
    ('Midnight Express', 'Action', 128, 8.1, 'A retired courier takes one last overnight job across the country.'),
    ('Monsoon Letters', 'Drama', 141, 8.6, 'Two strangers exchange letters during a long monsoon in Chennai.'),
    ('Pixel Heist', 'Comedy', 109, 7.4, 'A group of game testers accidentally plan a real bank robbery.'),
    ('The Last Orbit', 'Sci-Fi', 152, 8.9, 'A crew races to bring home a satellite before the sun flares.'),
    ('Haunted Lodge', 'Horror', 98, 6.9, 'Friends spend a weekend at a hill-station lodge that never lets guests leave.'),
    ('Cricket Nights', 'Sports', 134, 7.8, 'A street cricket team fights to play in the state finals.'),
]


class Command(BaseCommand):
    help = 'Creates an admin user (admin / admin123) and sample movies with shows'

    def handle(self, *args, **options):
        User = get_user_model()
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@quickshow.com', 'admin123')
            self.stdout.write('Admin created: admin / admin123')

        if Movie.objects.exists():
            return self.stdout.write('Movies already exist, skipping sample data.')

        now = timezone.localtime()
        shows = 0
        for i, (title, genre, runtime, rating, overview) in enumerate(SAMPLE):
            movie = Movie.objects.create(
                title=title, overview=overview, genres=genre, runtime=runtime, rating=rating,
                poster_url=f'https://picsum.photos/seed/qs{i}/400/600',
                backdrop_url=f'https://picsum.photos/seed/qb{i}/1200/600',
                release_date=now.date(),
            )
            for day in range(3):
                for hour, minute in [(10, 30), (14, 30), (19, 0)]:
                    when = now.replace(hour=hour, minute=minute, second=0, microsecond=0) + timedelta(days=day)
                    if when > now:
                        Show.objects.create(movie=movie, show_time=when, price=150)
                        shows += 1
        self.stdout.write(f'Seeded {len(SAMPLE)} movies and {shows} shows')
