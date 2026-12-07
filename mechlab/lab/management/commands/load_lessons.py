from django.core.management import call_command
from django.core.management.base import BaseCommand

from lab.demo_content import BUILTIN_COURSE_DETAILS
from lab.management.commands.seed_demo import DATA_COURSES
from lab.models import Course


class Command(BaseCommand):
    help = (
        "Add OPedu's built-in courses (automotive, electrical installation, workshop safety, "
        "physics) to the open class. Creates no accounts. Safe to run on every deploy: a course "
        "that is already there belongs to its editors and is not overwritten, and a built-in "
        "course added in a later release is loaded on its own. --force reloads them all."
    )

    def add_arguments(self, parser):
        parser.add_argument(
            "--force",
            action="store_true",
            help="Reload the built-in lessons even if they exist, overwriting edits to them.",
        )

    def handle(self, *args, **options):
        existing = set(
            Course.objects.filter(slug__in=BUILTIN_COURSE_DETAILS).values_list("slug", flat=True)
        )
        if existing and not options["force"]:
            added = [slug for slug in DATA_COURSES if slug not in existing]
            for slug in added:
                call_command("seed_demo", content_only=True, course=slug, stdout=self.stdout)
            filled = self._fill_missing_details(Course.objects.filter(slug__in=existing))
            if added:
                self.stdout.write(f"Added new built-in course(s): {', '.join(added)}.")
            else:
                self.stdout.write(
                    "Built-in lessons are already loaded; nothing changed"
                    + (f" except catalogue details for {filled} course(s)." if filled else ".")
                )
            return
        call_command("seed_demo", content_only=True, stdout=self.stdout)
        self._fill_missing_details(Course.objects.filter(slug__in=BUILTIN_COURSE_DETAILS))

    @staticmethod
    def _fill_missing_details(courses):
        """Catalogue details for built-in courses that have none yet (never edited)."""

        filled = 0
        for course in courses:
            if course.summary:
                continue
            for field, value in BUILTIN_COURSE_DETAILS[course.slug].items():
                setattr(course, field, value)
            course.save()
            filled += 1
        return filled
