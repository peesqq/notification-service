import logging

from celery import shared_task
from django.core.mail import send_mail
from django.template import Context, Template
from django.utils import timezone

from notifications.models import Mailing, Recipient

logger = logging.getLogger("notifications")


def send_recipient_email(mailing: Mailing, recipient: Recipient) -> None:
    body_template = Template(mailing.template.body)
    body = body_template.render(
        Context(
            {
                "full_name": recipient.full_name,
                "email": recipient.email,
            }
        )
    )

    send_mail(
        subject=mailing.template.subject,
        message=body,
        from_email=None,
        recipient_list=[recipient.email],
        fail_silently=False,
    )


@shared_task
def send_mailing_task(mailing_id: int) -> None:
    logger.info("Start mailing task. mailing_id=%s", mailing_id)

    mailing = Mailing.objects.select_related("template").get(id=mailing_id)

    if mailing.status not in (Mailing.Status.PENDING, Mailing.Status.PROCESSING):
        logger.info(
            "Mailing skipped because of invalid status. mailing_id=%s status=%s",
            mailing.id,
            mailing.status,
        )
        return

    mailing.status = Mailing.Status.PROCESSING
    mailing.started_at = mailing.started_at or timezone.now()
    mailing.save(update_fields=["status", "started_at"])

    recipients = mailing.recipients.filter(status=Recipient.Status.PENDING)
    total_recipients = recipients.count()

    logger.info(
        "Processing mailing recipients. mailing_id=%s recipients=%s",
        mailing.id,
        total_recipients,
    )

    for recipient in recipients:
        try:
            send_recipient_email(mailing, recipient)

            recipient.status = Recipient.Status.SENT
            recipient.sent_at = timezone.now()
            recipient.error_message = ""

            logger.info(
                "Email sent. mailing_id=%s recipient_id=%s email=%s",
                mailing.id,
                recipient.id,
                recipient.email,
            )

        except Exception as error:
            recipient.status = Recipient.Status.FAILED
            recipient.error_message = str(error)

            logger.exception(
                "Email sending failed. mailing_id=%s recipient_id=%s email=%s",
                mailing.id,
                recipient.id,
                recipient.email,
            )

        recipient.attempts += 1
        recipient.save(
            update_fields=[
                "status",
                "attempts",
                "error_message",
                "sent_at",
            ]
        )

    has_pending = mailing.recipients.filter(status=Recipient.Status.PENDING).exists()
    has_failed = mailing.recipients.filter(status=Recipient.Status.FAILED).exists()

    if has_pending:
        mailing.status = Mailing.Status.PROCESSING
    elif has_failed:
        mailing.status = Mailing.Status.FAILED
        mailing.finished_at = timezone.now()
    else:
        mailing.status = Mailing.Status.COMPLETED
        mailing.finished_at = timezone.now()

    mailing.save(update_fields=["status", "finished_at"])

    logger.info(
        "Mailing task finished. mailing_id=%s final_status=%s",
        mailing.id,
        mailing.status,
    )


@shared_task
def retry_failed_recipients_task(mailing_id: int) -> None:
    logger.info("Retry failed recipients. mailing_id=%s", mailing_id)

    mailing = Mailing.objects.get(id=mailing_id)

    updated_count = mailing.recipients.filter(status=Recipient.Status.FAILED).update(
        status=Recipient.Status.PENDING,
        error_message="",
    )

    logger.info(
        "Failed recipients moved to pending. mailing_id=%s count=%s",
        mailing.id,
        updated_count,
    )

    mailing.status = Mailing.Status.PENDING
    mailing.finished_at = None
    mailing.save(update_fields=["status", "finished_at"])

    send_mailing_task.delay(mailing.id)