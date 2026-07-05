from django.db import models


class EmailTemplate(models.Model):
    title = models.CharField(max_length=255)
    subject = models.CharField(max_length=255)
    body = models.TextField()

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title


class Mailing(models.Model):
    class Status(models.TextChoices):
        DRAFT = "draft", "Черновик"
        PENDING = "pending", "Ожидает отправки"
        PROCESSING = "processing", "В процессе"
        COMPLETED = "completed", "Завершена"
        FAILED = "failed", "Ошибка"

    template = models.ForeignKey(
        EmailTemplate,
        on_delete=models.PROTECT,
        related_name="mailings",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.DRAFT,
    )

    created_at = models.DateTimeField(auto_now_add=True)
    started_at = models.DateTimeField(null=True, blank=True)
    finished_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return f"Mailing #{self.id} - {self.status}"


class Recipient(models.Model):
    class Status(models.TextChoices):
        PENDING = "pending", "Ожидает отправки"
        SENT = "sent", "Отправлено"
        FAILED = "failed", "Ошибка"

    mailing = models.ForeignKey(
        Mailing,
        on_delete=models.CASCADE,
        related_name="recipients",
    )
    email = models.EmailField()
    full_name = models.CharField(max_length=255)

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.PENDING,
    )
    attempts = models.PositiveSmallIntegerField(default=0)
    error_message = models.TextField(blank=True)
    sent_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        ordering = ["id"]

    def __str__(self) -> str:
        return f"{self.full_name} <{self.email}>"
