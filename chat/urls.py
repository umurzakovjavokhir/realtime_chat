from django.urls import path
from chat.views import create_group, get_or_create_direct_room,upload_file


app_name = 'chat'
urlpatterns = [
    # ... boshqa url'lar
    path('create-group/', create_group, name='create_group'),
    path('direct/<int:user_id>/', get_or_create_direct_room, name='direct_chat'), # <-- SHU QATOR BORLIGINI TEKSHIRING
    path('upload/<int:room_id>/', upload_file, name='upload_file'),
]