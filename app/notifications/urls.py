from django.urls import include, path
from rest_framework.routers import DefaultRouter

from notifications.health import HealthCheckView
from notifications.views import EmailTemplateViewSet, MailingViewSet

router = DefaultRouter()
router.register("templates", EmailTemplateViewSet, basename="templates")
router.register("mailings", MailingViewSet, basename="mailings")

urlpatterns = [
    path("health/", HealthCheckView.as_view(), name="health-check"),
    path("", include(router.urls)),
]
