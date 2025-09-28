import os
import django
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack

# Django sozlamalarini ko‘rsatamiz
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "Telegram.settings")

# Django'ni ishga tushiramiz
django.setup()

# Endi routing import qilamiz (setup’dan keyin)
from Main.routing import websocket_urlpatterns
from django.core.asgi import get_asgi_application

application = ProtocolTypeRouter({
    "http": get_asgi_application(),
    "websocket": AuthMiddlewareStack(
        URLRouter(
            websocket_urlpatterns
        )
    ),
})
