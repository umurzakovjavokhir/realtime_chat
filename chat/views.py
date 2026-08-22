from asgiref.sync import async_to_sync
from django.http import JsonResponse
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.views.decorators.csrf import csrf_exempt

from .models import Room, Message
from channels.layers import get_channel_layer

@login_required
def create_group(request):
    if request.method == "POST":
        group_name = request.POST.get("group_name")
        member_ids = request.POST.getlist("members")

        # Guruh yaratish logikasi
        new_group = Room.objects.create(name=group_name, room_type="group")

        # A'zolarni qo'shish (o'zingizning DB strukturangizga qarab)
        # masalan: new_group.members.add(*member_ids, request.user.id)

        # Xabarnoma yuboriladigan barcha user ID-lari
        all_member_ids = set(member_ids)
        all_member_ids.add(str(request.user.id))

        channel_layer = get_channel_layer()

        for member_id in all_member_ids:
            async_to_sync(channel_layer.group_send)(
                f"user_{member_id}",
                {
                    "type": "new_group_created",
                    "group_id": new_group.id,
                    "group_name": new_group.name,
                },
            )

        return redirect("room_detail", room_id=new_group.id)


@login_required
def get_or_create_direct_room(request, user_id):
    target_user = get_object_or_404(User, id=user_id)
    if target_user == request.user:
        return redirect('home')

    # Direct chatni qidirish
    rooms = Room.objects.filter(room_type='direct', members=request.user).filter(members=target_user)

    if rooms.exists():
        room = rooms.first()
    else:
        room = Room.objects.create(room_type='direct')
        room.members.add(request.user, target_user)

    return redirect('room_detail', room_id=room.id)


@csrf_exempt
def upload_file(request, room_id):
    if request.method == 'POST':
        message_text = request.POST.get('message', '').strip()
        file = request.FILES.get('file')
        file_type = request.POST.get('file_type', '')

        if not message_text and not file:
            return JsonResponse({'error': 'Xabar yoki fayl yo\'q'}, status=400)

        try:
            room = Room.objects.get(id=room_id)
        except Room.DoesNotExist:
            return JsonResponse({'error': 'Room not found'}, status=404)

        msg_obj = Message(sender=request.user, room=room, content=message_text)

        if file:
            if file_type == 'image':
                msg_obj.image = file
            elif file_type == 'video':
                msg_obj.video = file

        msg_obj.save()
        msg_obj.refresh_from_db()

        image_url = msg_obj.image.url if getattr(msg_obj, 'image', None) and msg_obj.image else None
        video_url = msg_obj.video.url if getattr(msg_obj, 'video', None) and msg_obj.video else None

        # Websocket orqali barchaga yuborish
        channel_layer = get_channel_layer()
        async_to_sync(channel_layer.group_send)(
            f"chat_{room_id}",
            {
                "type": "chat_message",
                "message": msg_obj.content or "",
                "username": request.user.username,
                "timestamp": msg_obj.timestamp.strftime("%H:%M"),
                "image_url": image_url,
                "video_url": video_url,
            }
        )

        return JsonResponse({'status': 'ok'})

    return JsonResponse({'error': 'Invalid request'}, status=400)