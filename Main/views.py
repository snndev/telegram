import random
from django.core.mail import send_mail
from django.conf import settings
from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.utils import timezone
from django.contrib.auth.decorators import login_required
from django.contrib.auth import login
from .models import User, Chat, Message


@login_required(login_url='login')
def home(request, room_name="general", chat_id=None):
    current_user = request.user  

    if chat_id:
        # Bitta chat detail
        chat = get_object_or_404(Chat, id=chat_id)
        messages_q = chat.messages.order_by("created_at")

        context = {
            "current_user": current_user,
            "chat": chat,
            "messages": messages_q,
            "mode": "chat_detail",
        }
    else:
        # Dashboard
        users = User.objects.all()
        chats = Chat.objects.all()

        context = {
            "current_user": current_user,
            "users": users,
            "chats": chats,
            "mode": "dashboard",
        }

    return render(request, "home.html", context)


def user_login(request):
    """Login yoki yangi foydalanuvchi yaratish va verification kod yuborish"""
    if request.method == "POST":
        email = request.POST.get("email")
        first_name = request.POST.get("first_name")
        last_name = request.POST.get("last_name")

        if not email:
            messages.error(request, "Email kiritilmadi!")
            return redirect("login")

        try:
            user = User.objects.get(email=email)
        except User.DoesNotExist:
            # Yangi foydalanuvchi yaratish
            user = User.objects.create(
                first_name=first_name or "",
                last_name=last_name or "",
                email=email,
                username=f"{(first_name or 'user').lower()}{random.randint(1000,9999)}",
            )
            messages.success(request, "Yangi foydalanuvchi yaratildi ✅")

        # 6 xonali verification kod
        code = str(random.randint(100000, 999999))
        request.session["verification_code"] = code
        request.session["user_id"] = user.id

        # Email yuborish
        send_mail(
            "Telegram verification code",
            f"Your verification code is: {code}",
            settings.DEFAULT_FROM_EMAIL,
            [email],
            fail_silently=False,
        )

        messages.success(request, "Tasdiqlash kodi emailingizga yuborildi ✅")
        return redirect("verify")

    return render(request, "login.html")


def verify(request):
    """Emailga yuborilgan kodni tekshirish va login qilish"""
    if request.method == "POST":
        code = request.POST.get("code")
        session_code = request.session.get("verification_code")
        user_id = request.session.get("user_id")

        if not code:
            messages.error(request, "Kod kiritilmadi!")
            return redirect("verify")

        if code == session_code and user_id:
            try:
                user = User.objects.get(id=user_id)
                login(request, user)
                messages.success(request, "Muvaffaqiyatli tasdiqlandi ✅")
                return redirect("home")
            except User.DoesNotExist:
                messages.error(request, "Foydalanuvchi topilmadi!")
                return redirect("verify")
        else:
            messages.error(request, "Kod noto‘g‘ri!")
            return redirect("verify")

    return render(request, "verify.html")


@login_required(login_url='login')
def loginq(request):
    """Foydalanuvchi login sahifasi (agar alohida kerak bo‘lsa)"""
    return render(request, "loginq.html")
