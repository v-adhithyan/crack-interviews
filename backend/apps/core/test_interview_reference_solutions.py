from importlib import import_module
from types import SimpleNamespace

from django.apps import apps
from django.core.management import call_command
from django.db import connection
from django.test import TestCase

from .executor import run_submission
from .management.commands.seed_interview_track import PROBLEMS, TRACK
from .models import Question, Submission


class InterviewReferenceSolutionTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("seed_interview_track", create_missing=True, verbosity=0)

    def test_every_reference_solution_passes_the_track_cases(self):
        questions = Question.objects.filter(track_entries__section__track__slug=TRACK["slug"]).distinct()
        self.assertEqual(questions.count(), len(PROBLEMS))

        for question in questions:
            for language in Submission.Language.values:
                with self.subTest(question=question.slug, language=language):
                    submission = Submission.objects.create(
                        question=question,
                        language=language,
                        code=getattr(question, f"{language}_reference_solution"),
                    )
                    run_submission(submission, question.test_cases.all())
                    submission.refresh_from_db()
                    self.assertEqual(
                        submission.status,
                        Submission.Status.ACCEPTED,
                        submission.stderr or submission.stdout,
                    )
                    self.assertGreater(submission.total_count, 0)
                    self.assertEqual(submission.passed_count, submission.total_count)

    def test_backfill_repairs_blank_and_placeholder_fields_only(self):
        migration = import_module("apps.core.migrations.0031_backfill_interview_reference_solutions")
        two_sum = Question.objects.get(slug="two-sum")
        original_java = two_sum.java_reference_solution
        original_python = two_sum.python_reference_solution
        two_sum.java_reference_solution = (
            "// Reference solution for Two Sum\n"
            "// Use the canonical interview approach suggested by the problem tags.\n"
        )
        two_sum.python_reference_solution = " "
        two_sum.save(update_fields=["java_reference_solution", "python_reference_solution"])

        merge = Question.objects.get(slug="merge-strings-alternately")
        custom = (
            "# Reference solution for Merge Strings Alternately\n"
            "# Use the canonical interview approach suggested by the problem tags.\n"
            + merge.python_reference_solution
        )
        merge.python_reference_solution = custom
        merge.save(update_fields=["python_reference_solution"])

        migration.backfill_reference_solutions(apps, SimpleNamespace(connection=connection))

        two_sum.refresh_from_db()
        merge.refresh_from_db()
        self.assertEqual(two_sum.java_reference_solution, original_java)
        self.assertEqual(two_sum.python_reference_solution, original_python)
        self.assertEqual(merge.python_reference_solution, custom)
