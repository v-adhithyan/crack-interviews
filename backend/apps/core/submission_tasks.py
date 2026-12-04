import logging

from django.db import transaction

from .executor import run_submission
from .models import Submission

logger = logging.getLogger(__name__)


def run_code_submission(submission_id):
    """Evaluate a queued full submission and persist its test results."""
    with transaction.atomic():
        submission = (
            Submission.objects.select_for_update()
            .select_related("question")
            .filter(pk=submission_id)
            .first()
        )
        if submission is None or submission.status != Submission.Status.PENDING:
            return
        submission.status = Submission.Status.PROCESSING
        submission.save(update_fields=("status",))

    test_cases = submission.question.test_cases.all()
    try:
        run_submission(submission, test_cases)
    except Exception:
        logger.exception("Unable to run code submission %s", submission_id)
        Submission.objects.filter(pk=submission_id, status=Submission.Status.PROCESSING).update(
            status=Submission.Status.RUNTIME_ERROR,
            stderr="Unable to complete this submission. Please try again.",
        )
