from unittest.mock import patch

from django.test import TestCase
from django.urls import reverse


class HomeTests(TestCase):
    def test_get_lists_all_libs(self):
        response = self.client.get(reverse("home"))

        self.assertEqual(response.status_code, 200)
        for lib in ("Huey", "Dramatiq", "Django-Q2", "Procrastinate", "FlexiQ", "RQ"):
            self.assertContains(response, lib)

    @patch("core.views.dispatch")
    def test_post_dispatches(self, dispatch):
        response = self.client.post(reverse("home"), {"lib": "huey", "n": "3"})

        self.assertRedirects(response, reverse("home"))
        dispatch.assert_called_once_with("huey", 3)

    @patch("core.views.dispatch")
    def test_invalid_input_does_not_dispatch(self, dispatch):
        for data in (
            {"lib": "nope", "n": "3"},
            {"lib": "huey", "n": "abc"},
            {"lib": "huey", "n": "-1"},
        ):
            with self.subTest(data=data):
                response = self.client.post(reverse("home"), data)
                self.assertRedirects(response, reverse("home"))

        dispatch.assert_not_called()
