from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from .models import InterviewRoom, InterviewRoomShare


class InterviewAdminTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        users = get_user_model().objects
        cls.admin = users.create_superuser(username="interview-admin")
        cls.staff = users.create_user(username="interview-staff", is_staff=True)
        cls.room = InterviewRoom.objects.create(
            interviewer=cls.staff,
            title="Pair programming",
            code="print('candidate code')",
        )
        cls.share = InterviewRoomShare.objects.create(room=cls.room, email="reviewer@example.com")

    def test_live_interview_records_are_listed_and_searchable(self):
        self.client.force_login(self.admin)
        index = self.client.get(reverse("admin:app_list", args=["core"]))
        self.assertContains(index, "Interview rooms")
        self.assertContains(index, "Interview room shares")

        for model, record, visible in (
            ("interviewroom", self.room, self.room.title),
            ("interviewroomshare", self.share, self.share.email),
        ):
            with self.subTest(model=model):
                response = self.client.get(
                    reverse(f"admin:core_{model}_changelist"),
                    {"q": str(self.room.uuid)},
                )
                self.assertContains(response, visible)
                detail = self.client.get(reverse(f"admin:core_{model}_change", args=[record.pk]))
                self.assertContains(detail, visible)

    def test_staff_without_view_permission_cannot_see_interview_records(self):
        self.client.force_login(self.staff)
        for model in ("interviewroom", "interviewroomshare"):
            with self.subTest(model=model):
                response = self.client.get(reverse(f"admin:core_{model}_changelist"))
                self.assertEqual(response.status_code, 403)

    def test_admin_cannot_edit_live_interview_records(self):
        self.client.force_login(self.admin)
        for model, record in (("interviewroom", self.room), ("interviewroomshare", self.share)):
            with self.subTest(model=model):
                url = reverse(f"admin:core_{model}_change", args=[record.pk])
                self.assertEqual(self.client.post(url, {}).status_code, 403)
