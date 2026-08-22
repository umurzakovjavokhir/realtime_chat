from django.contrib import admin
from .models import Room,Message

@admin.register(Room)
class RoomAdmin(admin.ModelAdmin):
    list_display = ('name','room_type')
    list_filter = ('room_type',)
    search_fields = ('name',)

@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display = ('sender','room','content')
    list_filter = ('room',)