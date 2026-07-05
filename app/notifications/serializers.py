from rest_framework import serializers

from notifications.models import EmailTemplate, Mailing, Recipient


class EmailTemplateSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmailTemplate
        fields = (
            "id",
            "title",
            "subject",
            "body",
            "created_at",
            "updated_at",
        )
        read_only_fields = ("id", "created_at", "updated_at")


class RecipientSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recipient
        fields = (
            "id",
            "email",
            "full_name",
            "status",
            "attempts",
            "error_message",
            "sent_at",
        )
        read_only_fields = (
            "id",
            "status",
            "attempts",
            "error_message",
            "sent_at",
        )


class MailingSerializer(serializers.ModelSerializer):
    recipients = RecipientSerializer(many=True)

    class Meta:
        model = Mailing
        fields = (
            "id",
            "template",
            "status",
            "recipients",
            "created_at",
            "started_at",
            "finished_at",
        )
        read_only_fields = (
            "id",
            "status",
            "created_at",
            "started_at",
            "finished_at",
        )

    def create(self, validated_data):
        recipients_data = validated_data.pop("recipients")

        mailing = Mailing.objects.create(**validated_data)

        recipients = [
            Recipient(mailing=mailing, **recipient_data)
            for recipient_data in recipients_data
        ]

        Recipient.objects.bulk_create(recipients)

        return mailing


class MailingListSerializer(serializers.ModelSerializer):
    template_title = serializers.CharField(source="template.title", read_only=True)
    recipients_count = serializers.IntegerField(read_only=True)

    class Meta:
        model = Mailing
        fields = (
            "id",
            "template",
            "template_title",
            "status",
            "recipients_count",
            "created_at",
            "started_at",
            "finished_at",
        )


class MailingStatsSerializer(serializers.Serializer):
    mailing_id = serializers.IntegerField()
    status = serializers.CharField()
    total = serializers.IntegerField()
    pending = serializers.IntegerField()
    sent = serializers.IntegerField()
    failed = serializers.IntegerField()
