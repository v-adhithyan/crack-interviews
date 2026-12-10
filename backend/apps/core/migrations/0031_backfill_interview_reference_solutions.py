from django.db import migrations
from django.utils.text import slugify

from apps.core.management.commands.seed_interview_track import PROBLEMS, TRACK, build_reference_solution


def backfill_reference_solutions(apps, schema_editor):
    Question = apps.get_model("core", "Question")
    titles_by_slug = {slugify(title): title for _, title, _, _ in PROBLEMS}
    question_records = Question.objects.using(schema_editor.connection.alias)
    questions = question_records.filter(
        track_entries__section__track__slug=TRACK["slug"],
        slug__in=titles_by_slug,
        execution_mode="function",
        function_name="solve",
    ).distinct()

    for question in questions:
        title = titles_by_slug[question.slug]
        updates = {}
        for language, comment in (("java", "//"), ("python", "#")):
            field = f"{language}_reference_solution"
            solution = getattr(question, field).strip()
            placeholder = (
                f"{comment} Reference solution for {title}\n"
                f"{comment} Use the canonical interview approach"
            )
            is_placeholder = solution.startswith(placeholder) and all(
                line.strip().startswith(comment) for line in solution.splitlines() if line.strip()
            )
            if not solution or is_placeholder:
                updates[field] = build_reference_solution(title, language)
        if updates:
            question_records.filter(pk=question.pk).update(**updates)


class Migration(migrations.Migration):
    dependencies = [("core", "0030_interviewroomshare")]

    operations = [migrations.RunPython(backfill_reference_solutions, migrations.RunPython.noop)]
