from django.contrib import admin
from django.urls import path, include
from .views import home_view
urlpatterns = [
    path('',home_view,name='home'),
    path('room/<int:room_id>/', home_view, name='room_detail'),
]
