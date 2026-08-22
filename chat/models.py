from django.db import models
from django.contrib.auth.models import User

class Room(models.Model):
    ROOM_TYPES = [
        ('umumiy','Umumiy'),
        ('guruh','Guruh'),
        ('direct','Direct')
    ]

    name = models.CharField(max_length=100,blank=True,null=True)
    room_type = models.CharField(max_length=100,choices=ROOM_TYPES,default='guruh')
    members = models.ManyToManyField(User,blank=True,related_name='chat_rooms')
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name or f"{self.room_type}"


class Message(models.Model):
    room = models.ForeignKey(Room,on_delete=models.CASCADE,related_name='messages')
    sender = models.ForeignKey(User,on_delete=models.CASCADE)
    content = models.TextField()
    image = models.ImageField(upload_to='chat_images/', blank=True, null=True)
    video = models.FileField(upload_to='chat_videos/', blank=True, null=True)
    timestamp = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ['-timestamp']


