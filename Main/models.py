from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    number = models.CharField(max_length=15, unique=True, blank=True, null=True)
    bio = models.TextField(blank=True, null=True, max_length=300)
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True, default='defaultuser.jpg')

    def __str__(self):
        return self.username  


class Chat(models.Model):
    name = models.CharField(max_length=255, blank=True, null=True)  
    is_group = models.BooleanField(default=False)  
    participants = models.ManyToManyField(User, related_name="chats")  # faqat bizning User

    def __str__(self):
        if self.is_group and self.name:
            return self.name
        return f"Chat {self.id}"


class Message(models.Model):
    chat = models.ForeignKey(Chat, on_delete=models.CASCADE, related_name="messages")
    sender = models.ForeignKey(User, on_delete=models.CASCADE, related_name="messages")  
    text = models.TextField(blank=True, null=True)
    audio = models.FileField(upload_to="chat_audio/", blank=True, null=True)
    file = models.FileField(upload_to="chat_files/", blank=True, null=True)  
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_edited = models.BooleanField(default=False)
    is_deleted = models.BooleanField(default=False)
    viewed_by = models.ManyToManyField(User, related_name="viewed_messages", blank=True)

    def __str__(self):
        if self.text:
            return f"{self.sender} → {self.text[:30]}"
        elif self.file:
            return f"{self.sender} → 📎 {self.file.name}"
        return f"{self.sender} → [Bo‘sh xabar]"
