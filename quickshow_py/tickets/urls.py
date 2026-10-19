from django.contrib.auth import views as auth_views
from django.urls import path

from . import views

urlpatterns = [
    path('', views.home, name='home'),
    path('movie/<int:pk>/', views.movie_detail, name='movie_detail'),
    path('seats/<int:show_id>/', views.seat_select, name='seat_select'),
    path('checkout/<int:booking_id>/', views.checkout, name='checkout'),
    path('my-bookings/', views.my_bookings, name='my_bookings'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('login/', auth_views.LoginView.as_view(), name='login'),
    path('logout/', auth_views.LogoutView.as_view(), name='logout'),
    path('register/', views.register, name='register'),
]
