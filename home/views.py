from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from chat.models import Room


@login_required
def home_view(request, room_id=None):
    # 1. Umumiy (General) chatni bazadan olish yoki yaratish
    general_room, _ = Room.objects.get_or_create(
        room_type='umumiy',
        defaults={'name': 'Umumiy Chat'}
    )

    # 2. Barcha boshqa foydalanuvchilar va ularning online statusi
    users = User.objects.exclude(id=request.user.id).select_related('profile')

    # 3. Foydalanuvchi a'zo bo'lgan BARCHA guruhlar
    my_groups = Room.objects.filter(room_type='guruh', members=request.user)

    # 4. Aktiv chatni aniqlash va xavfsizlik tekshiruvi
    if room_id:
        active_room = get_object_or_404(Room, id=room_id)

        # Agar chat guruh yoki direct bo'lsa va foydalanuvchi unga a'zo bo'lmasa, home'ga otib yuborish
        if active_room.room_type != 'umumiy' and request.user not in active_room.members.all():
            return redirect('home')
    else:
        active_room = general_room

    # 5. Aktiv chatga tegishli bazadagi BARCHA xabarlarni yuklash
    messages = active_room.messages.select_related('sender').order_by('timestamp')

    # 6. Guruhga hali qo'shilmagan foydalanuvchilar (guruhga odam qo'shish uchun)
    non_members = []
    if active_room.room_type == 'guruh':
        non_members = User.objects.exclude(id__in=active_room.members.values_list('id', flat=True))

    context = {
        'general_room': general_room,
        'users': users,
        'my_groups': my_groups,
        'active_room': active_room,
        'messages': messages,
        'non_members': non_members,
    }
    return render(request, 'home/dashboard.html', context)