from django.contrib import admin

from notifications.models import EmailTemplate, Mailing, Recipient


@admin.register(EmailTemplate)
class EmailTemplateAdmin(admin.ModelAdmin):
    list_display = ("id", "title", "subject", "created_at")
    search_fields = ("title", "subject")


class RecipientInline(admin.TabularInline):
    model = Recipient
    extra = 0


@admin.register(Mailing)
class MailingAdmin(admin.ModelAdmin):
    list_display = ("id", "template", "status", "created_at", "started_at", "finished_at")
    list_filter = ("status",)
    inlines = [RecipientInline]


@admin.register(Recipient)
class RecipientAdmin(admin.ModelAdmin):
    list_display = ("id", "mailing", "email", "full_name", "status", "attempts", "sent_at")
    list_filter = ("status",)
    search_fields = ("email", "full_name")
