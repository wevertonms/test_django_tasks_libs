"""
ASGI config for config project.

It exposes the ASGI callable as a module-level variable named ``application``.

Also mounts the Chancy dashboard/API under ``/chancy/`` so it runs in the same
ASGI process as Django.
"""

import asyncio
import contextlib
import os

from django.core.asgi import get_asgi_application

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

django_app = get_asgi_application()

from django.conf import settings  # noqa: E402
from chancy import Worker  # noqa: E402
from chancy.contrib.django.auth import DjangoAuthBackend  # noqa: E402
from chancy.plugins.api import Api  # noqa: E402

from chancy_instance import chancy  # noqa: E402

CHANCY_PREFIX = "/chancy"
worker = Worker(chancy, register_signal_handlers=False)
chancy_app = Api(
    authentication_backend=DjangoAuthBackend(),
    secret_key=settings.SECRET_KEY,
).build_starlette_app(worker=worker, chancy=chancy)


async def _lifespan(receive, send):
    message = await receive()
    assert message["type"] == "lifespan.startup"
    await chancy.pool.open()
    notifications = asyncio.create_task(worker._maintain_notifications())
    await send({"type": "lifespan.startup.complete"})
    await receive()
    notifications.cancel()
    with contextlib.suppress(asyncio.CancelledError):
        await notifications
    await chancy.pool.close()
    await send({"type": "lifespan.shutdown.complete"})


async def application(scope, receive, send):
    if scope["type"] == "lifespan":
        await _lifespan(receive, send)
        return
    if scope["type"] in ("http", "websocket") and (
        scope["path"] == CHANCY_PREFIX
        or scope["path"].startswith(CHANCY_PREFIX + "/")
    ):
        scope = dict(scope)
        scope["root_path"] = scope.get("root_path", "") + CHANCY_PREFIX
        scope["path"] = scope["path"][len(CHANCY_PREFIX) :] or "/"
        await chancy_app(scope, receive, send)
        return
    await django_app(scope, receive, send)
