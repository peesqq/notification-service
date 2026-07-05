from django.urls import reverse
from rest_framework import status
from rest_framework.test import APITestCase

from notifications.models import EmailTemplate, Mailing, Recipient


class EmailTemplateApiTests(APITestCase):
    def test_create_email_template(self):
        response = self.client.post(
            "/api/templates/",
            {
                "title": "Welcome",
                "subject": "Добро пожаловать",
                "body": "Здравствуйте, {{ full_name }}!",
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(EmailTemplate.objects.count(), 1)
        self.assertEqual(EmailTemplate.objects.first().title, "Welcome")

    def test_get_templates_list(self):
        EmailTemplate.objects.create(
            title="Welcome",
            subject="Добро пожаловать",
            body="Текст письма",
        )

        response = self.client.get("/api/templates/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)


class MailingApiTests(APITestCase):
    def setUp(self):
        self.template = EmailTemplate.objects.create(
            title="Welcome",
            subject="Добро пожаловать",
            body="Здравствуйте, {{ full_name }}!",
        )

    def test_create_mailing_with_recipients(self):
        response = self.client.post(
            "/api/mailings/",
            {
                "template": self.template.id,
                "recipients": [
                    {
                        "email": "ivan@example.com",
                        "full_name": "Иван Иванов",
                    },
                    {
                        "email": "petr@example.com",
                        "full_name": "Пётр Петров",
                    },
                ],
            },
            format="json",
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Mailing.objects.count(), 1)
        self.assertEqual(Recipient.objects.count(), 2)

        mailing = Mailing.objects.first()
        self.assertEqual(mailing.status, Mailing.Status.DRAFT)

    def test_get_mailing_stats(self):
        mailing = Mailing.objects.create(template=self.template)
        Recipient.objects.create(
            mailing=mailing,
            email="ivan@example.com",
            full_name="Иван Иванов",
            status=Recipient.Status.SENT,
        )
        Recipient.objects.create(
            mailing=mailing,
            email="petr@example.com",
            full_name="Пётр Петров",
            status=Recipient.Status.FAILED,
        )

        response = self.client.get(f"/api/mailings/{mailing.id}/stats/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data["total"], 2)
        self.assertEqual(response.data["sent"], 1)
        self.assertEqual(response.data["failed"], 1)

    def test_cannot_start_empty_mailing(self):
        mailing = Mailing.objects.create(template=self.template)

        response = self.client.post(f"/api/mailings/{mailing.id}/start/")

        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertEqual(mailing.status, Mailing.Status.DRAFT)

    class HealthCheckTests(APITestCase):
        def test_health_check(self):
            response = self.client.get("/api/health/")

            self.assertEqual(response.status_code, status.HTTP_200_OK)
            self.assertEqual(response.data["status"], "ok")
            self.assertEqual(response.data["database"], "available")
