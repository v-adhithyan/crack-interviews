import hashlib
import hmac
import re

from django.conf import settings
from django.core.exceptions import ValidationError
from django.urls import reverse
from rest_framework.decorators import api_view, authentication_classes, parser_classes, permission_classes
from rest_framework.parsers import JSONParser
from rest_framework.response import Response

from .models import Question, TestCase
from .question_import import DuplicateQuestionSlug, import_question_payload, validate_question_payload


def validate_draft(payload):
    validate_question_payload(payload)
    question = payload["question"]
    for name in (
        "title", "slug", "description", "difficulty", "execution_mode", "function_name",
        "starter_code", "java_starter_code", "python_starter_code",
        "java_reference_solution", "python_reference_solution",
    ):
        value = question.get(name)
        if not isinstance(value, str) or not value.strip():
            raise ValidationError(f"{name} must be a non-empty string.")
        Question._meta.get_field(name).run_validators(value)

    if question["execution_mode"] != Question.ExecutionMode.FUNCTION:
        raise ValidationError("Drafts must use function execution.")
    if not re.fullmatch(r"[A-Za-z_][A-Za-z_0-9]*", question["function_name"]):
        raise ValidationError("function_name must be a valid identifier.")

    test_cases = payload["test_cases"]
    if not 1 <= len(test_cases) <= 100:
        raise ValidationError("A draft must contain between 1 and 100 test cases.")
    for index, case in enumerate(test_cases, start=1):
        if (
            not isinstance(case["name"], str)
            or len(case["name"]) > TestCase._meta.get_field("name").max_length
            or not isinstance(case["expected_output"], str)
            or not isinstance(case.get("stdin", ""), str)
            or not isinstance(case.get("function_args"), list)
            or "expected_value" not in case
            or type(case["order"]) is not int
            or not 0 <= case["order"] <= 2_147_483_647
            or type(case["is_sample"]) is not bool
            or type(case["is_hidden"]) is not bool
            or case["is_sample"] == case["is_hidden"]
        ):
            raise ValidationError(f"Test case #{index} has invalid values.")


@api_view(["POST"])
@authentication_classes([])
@permission_classes([])
@parser_classes([JSONParser])
def question_draft(request, *, validate_only=False):
    digest = settings.QUESTION_DRAFT_TOKEN_SHA256
    if not digest:
        return Response({"detail": "Question draft import is disabled."}, status=503)

    prefix, _, token = request.headers.get("Authorization", "").partition(" ")
    supplied_digest = hashlib.sha256(token.encode()).hexdigest()
    if prefix != "Bearer" or not token or not hmac.compare_digest(digest, supplied_digest):
        return Response({"detail": "A question draft token is required."}, status=401)

    payload = request.data
    try:
        validate_draft(payload)
        slug = payload["question"]["slug"]
        if validate_only:
            if Question.objects.filter(slug=slug).exists():
                raise DuplicateQuestionSlug
            return Response({"slug": slug, "test_case_count": len(payload["test_cases"]), "valid": True})
        question, count, _ = import_question_payload(payload, draft=True)
    except ValidationError as exc:
        return Response({"detail": " ".join(exc.messages)}, status=400)
    except DuplicateQuestionSlug:
        return Response({"detail": "A question with this slug already exists."}, status=409)

    return Response({
        "slug": question.slug,
        "is_active": question.is_active,
        "test_case_count": count,
        "admin_path": reverse("admin:core_question_change", args=[question.pk]),
    }, status=201)
