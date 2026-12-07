"""The Physics course (Senior 2 and Senior 4): its content, how deploys load it, and a learner
working through a lesson."""

from io import StringIO
from unittest import mock

from django.contrib.auth import get_user_model
from django.core.cache import cache
from django.core.management import call_command
from django.test import Client, TestCase

from .management.commands.seed_demo import DATA_COURSES
from .models import Attempt, Course, Lesson, SimulationScenario
from .physics_content import PHYSICS_COURSE, S2_UNITS, S4_UNITS
from .scenario_runtime import consequence_for, resolved_steps
from .scenario_validation import validate_scenario_for_publication

SLUG = PHYSICS_COURSE["slug"]


class PhysicsContentTests(TestCase):
    """The data itself, before anything is loaded."""

    def test_every_unit_of_both_books_has_a_module_and_a_lesson(self):
        self.assertEqual((len(S2_UNITS), len(S4_UNITS)), (15, 12))
        modules = PHYSICS_COURSE["modules"]
        self.assertEqual(len(modules), 27)
        self.assertEqual(modules[0]["code"], "s2-unit-01")
        self.assertEqual(modules[-1]["code"], "s4-unit-12")
        self.assertEqual(len({lesson["slug"] for m in modules for lesson in m["lessons"]}), 27)

    def test_every_step_has_one_right_answer_and_explains_every_wrong_one(self):
        for module in PHYSICS_COURSE["modules"]:
            for lesson in module["lessons"]:
                self.assertGreaterEqual(len(lesson["steps"]), 5, lesson["slug"])
                self.assertEqual(len(lesson["knowledge_check"]["questions"]), 3, lesson["slug"])
                for step in lesson["steps"]:
                    actions = [choice["action_code"] for choice in step["choices"]]
                    self.assertEqual(len(actions), len(set(actions)), step["code"])
                    self.assertIn(step["action_code"], actions)
                    wrong = set(actions) - {step["action_code"]}
                    self.assertEqual(wrong, set(step["mistakes"]), step["code"])
                    self.assertTrue(all(m["message"] for m in step["mistakes"].values()))

    def test_safety_steps_mark_unsafe_choices_as_hazards(self):
        safety_steps = [
            step
            for module in PHYSICS_COURSE["modules"]
            for lesson in module["lessons"]
            for step in lesson["steps"]
            if step["safety_critical"]
        ]
        self.assertGreaterEqual(len(safety_steps), 15)
        for step in safety_steps:
            effects = {mistake["effect"] for mistake in step["mistakes"].values()}
            self.assertEqual(effects, {"hazard"}, step["code"])

    def test_the_course_credits_reb(self):
        self.assertIn("Rwanda Basic Education Board", PHYSICS_COURSE["description"])
        for code, competency in PHYSICS_COURSE["competencies"].items():
            self.assertTrue(competency["curriculum_reference"].startswith("REB Physics"), code)


class PhysicsLoadingTests(TestCase):
    def test_a_fresh_server_gets_the_course_published_and_valid(self):
        call_command("load_lessons", stdout=StringIO())
        course = Course.objects.get(slug=SLUG)
        self.assertTrue(course.is_published)
        self.assertEqual(course.access, Course.Access.PUBLIC)
        self.assertTrue(course.summary)
        self.assertEqual(
            list(course.modules.order_by("order").values_list("code", flat=True)),
            [module["code"] for module in PHYSICS_COURSE["modules"]],
        )
        self.assertEqual(course.competencies.count(), 27)
        lessons = course.lessons.filter(status=Lesson.Status.PUBLISHED)
        self.assertEqual(lessons.count(), 27)
        scenarios = SimulationScenario.objects.filter(lesson__course=course)
        self.assertEqual(scenarios.count(), 27)
        for scenario in scenarios:
            validate_scenario_for_publication(scenario)
            self.assertNotIn("scene", scenario.definition)
            self.assertTrue(all(step.get("choices") for step in scenario.definition["steps"]))

    def test_a_server_with_the_older_courses_gets_physics_and_keeps_its_edits(self):
        # A server set up before the physics course existed.
        older = {slug: spec for slug, spec in DATA_COURSES.items() if slug != SLUG}
        with mock.patch.dict(DATA_COURSES, older, clear=True):
            call_command("load_lessons", stdout=StringIO())
        self.assertFalse(Course.objects.filter(slug=SLUG).exists())
        safety = Course.objects.get(slug="workshop-safety-essentials")
        safety.title = "Edited by the school"
        safety.save()

        output = StringIO()
        call_command("load_lessons", stdout=output)
        self.assertIn(SLUG, output.getvalue())
        self.assertEqual(Course.objects.get(slug=SLUG).lessons.count(), 27)
        safety.refresh_from_db()
        self.assertEqual(safety.title, "Edited by the school")

        # The next deploy changes nothing, including edits to the physics course.
        physics = Course.objects.get(slug=SLUG)
        physics.summary = "Our school's own summary."
        physics.save()
        call_command("load_lessons", stdout=StringIO())
        physics.refresh_from_db()
        self.assertEqual(physics.summary, "Our school's own summary.")
        self.assertEqual(SimulationScenario.objects.filter(lesson__course=physics).count(), 27)


class PhysicsLearnerTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        call_command("load_lessons", stdout=StringIO())
        cls.learner = get_user_model().objects.create_user(
            username="s2learner@example.com", password="a-long-test-password-1"
        )

    def setUp(self):
        cache.clear()

    def test_anyone_can_open_a_physics_lesson_from_the_courses_page(self):
        client = Client()
        detail = client.get(f"/api/v1/courses/{SLUG}/").json()
        self.assertEqual(len(detail["lessons"]), 27)
        self.assertTrue(all(lesson["canTry"] for lesson in detail["lessons"]))
        practice = client.get(
            f"/api/v1/courses/{SLUG}/lessons/{detail['lessons'][0]['id']}/practice/"
        )
        self.assertEqual(practice.status_code, 200)

    def test_a_learner_enrols_answers_wrongly_learns_why_and_passes(self):
        client = Client()
        client.force_login(self.learner)
        lesson = Lesson.objects.get(course__slug=SLUG, slug="s2-linear-motion")
        enrolled = client.post(f"/api/v1/catalogue/{lesson.pk}/enroll/")
        self.assertEqual(enrolled.status_code, 201, enrolled.content)
        started = client.post(
            f"/api/v1/assignments/{enrolled.json()['assignmentId']}/start/",
            {},
            content_type="application/json",
        )
        self.assertIn(started.status_code, (200, 201), started.content)
        attempt = Attempt.objects.get(pk=started.json()["attempt"]["id"])

        def act(action):
            return client.post(
                f"/api/v1/attempts/{attempt.pk}/actions/",
                {"action": action},
                content_type="application/json",
            ).json()

        wrong = act("acceleration_48")
        self.assertFalse(wrong["correct"])
        self.assertIn("divided by time", wrong["message"])
        for step in resolved_steps(attempt.scenario.definition):
            self.assertTrue(act(step["action_code"])["correct"], step["code"])
        result = client.post(f"/api/v1/attempts/{attempt.pk}/complete/").json()["attempt"]
        self.assertGreaterEqual(float(result["score"]), 80)

    def test_an_unsafe_choice_is_a_hazard(self):
        scenario = SimulationScenario.objects.get(lesson__slug="s2-applications-of-electrostatics")
        step = next(s for s in scenario.definition["steps"] if s["code"] == "lightning")
        consequence = consequence_for(scenario.definition, step, "lightning_tree")
        self.assertEqual(consequence["effect"], "hazard")
