import csv
import io
import json

from django import forms
from django.contrib import admin, messages
from django.contrib.admin.models import LogEntry
from django.contrib.admin.utils import quote
from django.contrib.auth import get_user_model
from django.contrib.auth.admin import UserAdmin
from django.core.exceptions import ValidationError
from django.db import transaction
from django.urls import reverse
from django.shortcuts import redirect, render
from django.urls import path
from django.utils.html import format_html

from .admin_permissions import ReadOnlyModelAdmin
from .question_import import DuplicateQuestionSlug, import_question_payload, validate_question_payload
from .models import (
    AdminApiToken, InterviewRoom, InterviewRoomShare, Question, Submission, Tag, TestCase,
    TestCaseResult, Track, TrackQuestion, TrackSection,
)


User = get_user_model()
admin.site.unregister(User)


@admin.register(User)
class RelatedRecordsUserAdmin(UserAdmin):
    change_form_template = "admin/auth/user/related_records_change_form.html"

    def render_change_form(self, request, context, add=False, change=False, form_url="", obj=None):
        if change and obj is not None and request.user.is_superuser and not context["is_popup"]:
            context["user_related_records"] = self.get_related_records(obj)
        return super().render_change_form(request, context, add, change, form_url, obj)

    def get_related_records(self, user):
        groups = []
        for relation in user._meta.get_fields(include_hidden=True):
            if not relation.auto_created or not (relation.one_to_many or relation.one_to_one):
                continue

            model = relation.related_model
            opts = model._meta
            if opts.auto_created:
                continue

            timestamp = next(
                (field.name for field in opts.fields if getattr(field, "auto_now_add", False)),
                None,
            )
            if model is LogEntry:
                timestamp = "action_time"

            columns = ("pk", timestamp) if timestamp else ("pk",)
            ordering = (f"-{timestamp}", "-pk") if timestamp else ("-pk",)
            rows = (
                model._base_manager.filter(**{relation.field.name: user})
                .order_by(*ordering)
                .values_list(*columns)[:30]
            )
            records = []
            for pk, *dates in rows:
                url = None
                if self.admin_site.is_registered(model):
                    url = reverse(
                        f"admin:{opts.app_label}_{opts.model_name}_change",
                        args=(quote(pk),),
                        current_app=self.admin_site.name,
                    )
                records.append({"pk": pk, "created_at": dates[0] if dates else None, "url": url})

            if records:
                groups.append({"label": opts.verbose_name_plural, "records": records})

        return sorted(groups, key=lambda group: str(group["label"]).lower())


class CsvImportForm(forms.Form):
    csv_file = forms.FileField(required=False, help_text="Upload a CSV file.")
    csv_text = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={"rows": 14, "class": "vLargeTextField"}),
        help_text="Or paste CSV content here.",
    )
    replace_existing = forms.BooleanField(
        required=False,
        initial=False,
        help_text="Delete existing test cases for this question before importing.",
    )

    def clean(self):
        cleaned_data = super().clean()
        csv_file = cleaned_data.get("csv_file")
        csv_text = cleaned_data.get("csv_text", "").strip()
        if not csv_file and not csv_text:
            raise ValidationError("Upload a CSV file or paste CSV content.")
        if csv_file and csv_text:
            raise ValidationError("Use either a CSV file or pasted CSV content, not both.")
        return cleaned_data

    def csv_content(self):
        csv_file = self.cleaned_data.get("csv_file")
        if csv_file:
            return csv_file.read().decode("utf-8-sig")
        return self.cleaned_data.get("csv_text", "")


class QuestionJsonImportForm(forms.Form):
    json_text = forms.CharField(
        widget=forms.Textarea(attrs={"rows": 24, "class": "vLargeTextField"}),
        help_text="Paste the JSON generated from prompts/generate-question-and-test-cases-json.md.",
    )
    replace_existing = forms.BooleanField(
        required=False,
        initial=False,
        help_text="If a question with the same slug exists, update it and replace its test cases.",
    )

    def clean_json_text(self):
        raw_json = self.cleaned_data["json_text"]
        try:
            payload = json.loads(raw_json)
        except json.JSONDecodeError as exc:
            raise ValidationError(f"Paste valid JSON. {exc.msg}") from exc

        validate_question_payload(payload)
        self.payload = payload
        return raw_json


class TestCaseInline(admin.TabularInline):
    model = TestCase
    extra = 1
    fields = ["name", "stdin", "function_args", "expected_value", "expected_output", "is_sample", "is_hidden", "order"]


@admin.register(Question)
class QuestionAdmin(admin.ModelAdmin):
    list_display = ["title", "difficulty", "execution_mode", "function_name", "is_active", "test_case_count", "test_case_csv", "created_at"]
    list_filter = ["difficulty", "execution_mode", "is_active", "tags"]
    search_fields = ["title", "description"]
    prepopulated_fields = {"slug": ("title",)}
    filter_horizontal = ["tags"]
    inlines = [TestCaseInline]
    change_form_template = "admin/core/question/change_form.html"
    change_list_template = "admin/core/question/change_list.html"
    fieldsets = (
        (None, {"fields": ("title", "slug", "description", "difficulty", "tags", "is_active")}),
        ("Execution", {"fields": ("execution_mode", "function_name", "comparison_mode")}),
        ("Starter code", {"fields": ("starter_code", "java_starter_code", "python_starter_code")}),
        ("Reference solutions", {"fields": ("java_reference_solution", "python_reference_solution"), "classes": ("collapse",)}),
    )

    def test_case_count(self, obj):
        return obj.test_cases.count()

    def test_case_csv(self, obj):
        url = reverse("admin:core_question_import_test_cases", args=[obj.pk])
        return format_html('<a class="button" href="{}">Import CSV</a>', url)

    test_case_csv.short_description = "Test cases"

    def get_urls(self):
        return [
            path("import-question-json/", self.admin_site.admin_view(self.import_question_json), name="core_question_import_json"),
            path("<int:question_id>/import-test-cases/", self.admin_site.admin_view(self.import_test_cases), name="core_question_import_test_cases"),
            *super().get_urls(),
        ]

    def changelist_view(self, request, extra_context=None):
        extra_context = extra_context or {}
        extra_context["import_question_json_url"] = reverse("admin:core_question_import_json")
        return super().changelist_view(request, extra_context=extra_context)

    def import_question_json(self, request):
        if request.method == "POST":
            form = QuestionJsonImportForm(request.POST)
            if form.is_valid():
                payload = form.payload
                try:
                    question, created_cases, created = import_question_payload(
                        payload, replace_existing=form.cleaned_data["replace_existing"]
                    )
                except DuplicateQuestionSlug:
                    self.message_user(
                        request,
                        "A question with this slug already exists. Enable replace existing to update it.",
                        level=messages.ERROR,
                    )
                    return render(request, "admin/core/question/import_question_json.html", {"form": form})

                action = "Created" if created else "Updated"
                self.message_user(request, f"{action} question and imported {created_cases} test cases.", level=messages.SUCCESS)
                return redirect(f"../{question.pk}/change/")
        else:
            form = QuestionJsonImportForm()

        return render(request, "admin/core/question/import_question_json.html", {"form": form})

    def import_test_cases(self, request, question_id):
        question = self.get_object(request, question_id)
        if question is None:
            self.message_user(request, "Question not found.", level=messages.ERROR)
            return redirect("..")

        if request.method == "POST":
            form = CsvImportForm(request.POST, request.FILES)
            if form.is_valid():
                content = form.csv_content()
                reader = csv.DictReader(io.StringIO(content))
                required_fields = {"name", "expected_output", "is_sample", "is_hidden", "order"}
                missing_fields = required_fields - set(reader.fieldnames or [])
                if missing_fields:
                    self.message_user(
                        request,
                        f"Missing CSV columns: {', '.join(sorted(missing_fields))}.",
                        level=messages.ERROR,
                    )
                    return render(request, "admin/core/question/import_test_cases.html", {"form": form, "question": question})

                created = 0
                with transaction.atomic():
                    if form.cleaned_data["replace_existing"]:
                        question.test_cases.all().delete()
                    for row in reader:
                        function_args = row.get("function_args", "").strip()
                        expected_value = row.get("expected_value", "").strip()
                        TestCase.objects.create(
                            question=question,
                            name=row.get("name", ""),
                            stdin=row.get("stdin", ""),
                            function_args=json.loads(function_args) if function_args else None,
                            expected_value=json.loads(expected_value) if expected_value else None,
                            expected_output=row.get("expected_output", ""),
                            is_sample=row.get("is_sample", "").lower() in {"1", "true", "yes", "y"},
                            is_hidden=row.get("is_hidden", "true").lower() in {"1", "true", "yes", "y"},
                            order=int(row.get("order") or 0),
                        )
                        created += 1
                action = "Replaced and imported" if form.cleaned_data["replace_existing"] else "Imported"
                self.message_user(request, f"{action} {created} test cases.", level=messages.SUCCESS)
                return redirect(f"../../{question_id}/change/")
        else:
            form = CsvImportForm()

        return render(request, "admin/core/question/import_test_cases.html", {"form": form, "question": question})


@admin.register(Tag)
class TagAdmin(admin.ModelAdmin):
    list_display = ["name", "slug"]
    prepopulated_fields = {"slug": ("name",)}
    search_fields = ["name", "slug"]


class TrackQuestionInline(admin.TabularInline):
    model = TrackQuestion
    extra = 1
    autocomplete_fields = ["question"]
    fields = ["question", "order", "is_required", "recommended_time_minutes", "pattern_note"]


@admin.register(TrackSection)
class TrackSectionAdmin(admin.ModelAdmin):
    list_display = ["track", "title", "order"]
    list_filter = ["track"]
    search_fields = ["title", "track__title"]
    inlines = [TrackQuestionInline]


class TrackSectionInline(admin.TabularInline):
    model = TrackSection
    extra = 1
    fields = ["title", "description", "order"]


@admin.register(Track)
class TrackAdmin(admin.ModelAdmin):
    list_display = ["title", "slug", "is_active", "section_count", "created_at"]
    list_filter = ["is_active"]
    search_fields = ["title", "description", "slug"]
    prepopulated_fields = {"slug": ("title",)}
    inlines = [TrackSectionInline]

    def section_count(self, obj):
        return obj.sections.count()


@admin.register(TrackQuestion)
class TrackQuestionAdmin(admin.ModelAdmin):
    list_display = ["section", "question", "order", "is_required", "recommended_time_minutes"]
    list_filter = ["section__track", "is_required"]
    search_fields = ["question__title", "section__title", "section__track__title"]
    autocomplete_fields = ["question"]


@admin.register(TestCase)
class TestCaseAdmin(admin.ModelAdmin):
    list_display = ["question", "name", "is_sample", "is_hidden", "order"]
    list_filter = ["is_sample", "is_hidden", "question"]
    search_fields = ["name", "question__title"]


class TestCaseResultInline(admin.TabularInline):
    model = TestCaseResult
    extra = 0
    can_delete = False
    readonly_fields = ["test_case", "status", "stdout", "stderr", "expected_output", "execution_time_ms"]


@admin.register(Submission)
class SubmissionAdmin(admin.ModelAdmin):
    list_display = ["question", "user", "kind", "language", "status", "passed_count", "total_count", "execution_time_ms", "solve_time_seconds", "created_at"]
    list_filter = ["kind", "language", "status", "question", "user"]
    search_fields = ["question__title", "user__username", "user__email", "code"]
    readonly_fields = ["user", "question", "kind", "language", "code", "status", "stdout", "stderr", "execution_time_ms", "solve_time_seconds", "passed_count", "total_count", "created_at"]
    inlines = [TestCaseResultInline]


@admin.register(AdminApiToken)
class AdminApiTokenAdmin(admin.ModelAdmin):
    list_display = ["user", "created_at", "last_used_at"]
    list_filter = ["created_at", "last_used_at"]
    search_fields = ["user__username", "user__email"]
    readonly_fields = ["user", "token", "created_at", "last_used_at"]


admin.site.register(TestCaseResult, ReadOnlyModelAdmin)


@admin.register(InterviewRoom)
class InterviewRoomAdmin(ReadOnlyModelAdmin):
    list_display = ("title", "interviewer", "candidate_name", "language", "is_closed", "updated_at")
    list_filter = ("is_closed", "language", "created_at")
    list_select_related = ("interviewer",)
    search_fields = ("title", "=uuid", "interviewer__username", "interviewer__email", "candidate_name", "candidate_email")


@admin.register(InterviewRoomShare)
class InterviewRoomShareAdmin(ReadOnlyModelAdmin):
    list_display = ("email", "room", "created_at")
    list_filter = ("created_at",)
    list_select_related = ("room",)
    search_fields = ("email", "room__title", "=room__uuid")
