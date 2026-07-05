from django.db.models import Count
from rest_framework import filters, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response

from notifications.models import EmailTemplate, Mailing, Recipient
from notifications.serializers import (
    EmailTemplateSerializer,
    MailingListSerializer,
    MailingSerializer,
    MailingStatsSerializer,
)
from notifications.tasks import retry_failed_recipients_task, send_mailing_task


class EmailTemplateViewSet(viewsets.ModelViewSet):
    queryset = EmailTemplate.objects.all()
    serializer_class = EmailTemplateSerializer

    search_fields = ("title", "subject")
    ordering_fields = ("id", "title", "created_at", "updated_at")
    ordering = ("-created_at",)


class MailingViewSet(viewsets.ModelViewSet):
    queryset = (
        Mailing.objects
        .select_related("template")
        .prefetch_related("recipients")
        .annotate(recipients_count=Count("recipients"))
    )

    filterset_fields = ("status", "template")
    search_fields = ("template__title", "template__subject")
    ordering_fields = (
        "id",
        "status",
        "created_at",
        "started_at",
        "finished_at",
        "recipients_count",
    )
    ordering = ("-created_at",)

    def get_serializer_class(self):
        if self.action == "list":
            return MailingListSerializer

        return MailingSerializer

    @action(detail=True, methods=["post"])
    def start(self, request, pk=None):
        mailing = self.get_object()

        if mailing.status != Mailing.Status.DRAFT:
            return Response(
                {"detail": "Рассылку можно запустить только из статуса draft."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        if not mailing.recipients.exists():
            return Response(
                {"detail": "Нельзя запустить рассылку без получателей."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        mailing.status = Mailing.Status.PENDING
        mailing.save(update_fields=["status"])

        send_mailing_task.delay(mailing.id)

        return Response(
            {"detail": "Рассылка поставлена в очередь на отправку."},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["post"], url_path="retry-failed")
    def retry_failed(self, request, pk=None):
        mailing = self.get_object()

        failed_count = mailing.recipients.filter(
            status=Recipient.Status.FAILED,
        ).count()

        if failed_count == 0:
            return Response(
                {"detail": "Нет получателей со статусом failed."},
                status=status.HTTP_400_BAD_REQUEST,
            )

        retry_failed_recipients_task.delay(mailing.id)

        return Response(
            {"detail": f"Повторная отправка запущена для {failed_count} получателей."},
            status=status.HTTP_200_OK,
        )

    @action(detail=True, methods=["get"])
    def stats(self, request, pk=None):
        mailing = self.get_object()

        total = mailing.recipients.count()
        pending = mailing.recipients.filter(status=Recipient.Status.PENDING).count()
        sent = mailing.recipients.filter(status=Recipient.Status.SENT).count()
        failed = mailing.recipients.filter(status=Recipient.Status.FAILED).count()

        serializer = MailingStatsSerializer(
            {
                "mailing_id": mailing.id,
                "status": mailing.status,
                "total": total,
                "pending": pending,
                "sent": sent,
                "failed": failed,
            }
        )

        return Response(serializer.data)
