from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction

from .models import Question, TestCase


class DuplicateQuestionSlug(Exception):
    pass


def validate_question_payload(payload):
    if not isinstance(payload, dict):
        raise ValidationError("The imported JSON must be an object.")
    if not isinstance(payload.get("question"), dict):
        raise ValidationError('The imported JSON must include a "question" object.')
    if not isinstance(payload.get("test_cases"), list):
        raise ValidationError('The imported JSON must include a "test_cases" array.')

    question = payload["question"]
    required_question_fields = {
        "title",
        "slug",
        "description",
        "difficulty",
        "execution_mode",
        "function_name",
        "starter_code",
        "java_starter_code",
        "python_starter_code",
    }
    missing_question_fields = required_question_fields - set(question)
    if missing_question_fields:
        raise ValidationError(f"Missing question fields: {', '.join(sorted(missing_question_fields))}.")

    if question["difficulty"] not in Question.Difficulty.values:
        raise ValidationError("Question difficulty must be easy, medium, or hard.")
    if question["execution_mode"] not in Question.ExecutionMode.values:
        raise ValidationError("Question execution_mode must be stdin or function.")
    comparison_mode = question.get("comparison_mode", Question.ComparisonMode.ORDERED)
    if comparison_mode not in Question.ComparisonMode.values:
        raise ValidationError("Question comparison_mode is invalid.")

    required_case_fields = {"name", "expected_output", "is_sample", "is_hidden", "order"}
    for index, test_case in enumerate(payload["test_cases"], start=1):
        if not isinstance(test_case, dict):
            raise ValidationError(f"Test case #{index} must be an object.")
        missing_case_fields = required_case_fields - set(test_case)
        if missing_case_fields:
            raise ValidationError(f"Test case #{index} is missing fields: {', '.join(sorted(missing_case_fields))}.")



def import_question_payload(payload, *, replace_existing=False, draft=False):
    question_data = payload["question"]
    question_fields = {
        "title": question_data["title"],
        "slug": question_data["slug"],
        "description": question_data["description"],
        "difficulty": question_data["difficulty"],
        "execution_mode": question_data["execution_mode"],
        "function_name": question_data.get("function_name", ""),
        "comparison_mode": question_data.get("comparison_mode", Question.ComparisonMode.ORDERED),
        "is_active": question_data.get("is_active", True),
        "starter_code": question_data["starter_code"],
        "java_starter_code": question_data["java_starter_code"],
        "python_starter_code": question_data["python_starter_code"],
        "java_reference_solution": question_data.get("java_reference_solution", ""),
        "python_reference_solution": question_data.get("python_reference_solution", ""),
    }

    if draft:
        question_fields["is_active"] = False

    try:
        with transaction.atomic():
            existing = Question.objects.select_for_update().filter(slug=question_data["slug"]).first()
            if existing is not None and not replace_existing:
                raise DuplicateQuestionSlug
            if existing is None:
                question = Question.objects.create(**question_fields)
            else:
                question = existing
                for field, value in question_fields.items():
                    setattr(question, field, value)
                question.save()
                question.test_cases.all().delete()

            for case_data in payload["test_cases"]:
                TestCase.objects.create(
                    question=question,
                    name=case_data.get("name", ""),
                    stdin=case_data.get("stdin", ""),
                    function_args=case_data.get("function_args"),
                    expected_value=case_data.get("expected_value"),
                    expected_output=case_data.get("expected_output", ""),
                    is_sample=bool(case_data.get("is_sample", False)),
                    is_hidden=bool(case_data.get("is_hidden", True)),
                    order=int(case_data.get("order") or 0),
                )

    except IntegrityError:
        if not replace_existing and Question.objects.filter(slug=question_data["slug"]).exists():
            raise DuplicateQuestionSlug from None
        raise

    return question, len(payload["test_cases"]), existing is None
