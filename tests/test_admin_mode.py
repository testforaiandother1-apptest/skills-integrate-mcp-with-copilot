import json
import tempfile
import unittest
from pathlib import Path

from fastapi import HTTPException
from fastapi.security import HTTPBasicCredentials

from src import app as app_module


class AdminModeTests(unittest.TestCase):
    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.original_teachers_file = app_module.teachers_file
        app_module.teachers_file = Path(self.temp_dir.name) / "teachers.json"

    def tearDown(self):
        app_module.teachers_file = self.original_teachers_file
        self.temp_dir.cleanup()

    def write_teacher_accounts(self, accounts):
        app_module.teachers_file.write_text(
            json.dumps({"teachers": accounts}),
            encoding="utf-8",
        )

    def test_activity_listing_is_public_and_mutations_require_teacher_auth(self):
        routes = {
            (route.path, method): route
            for route in app_module.app.routes
            if hasattr(route, "methods")
            for method in route.methods
        }

        self.assertNotIn(
            app_module.authenticate_teacher,
            [dependency.call for dependency in routes[("/activities", "GET")].dependant.dependencies],
        )
        for route_key in (
            ("/activities/{activity_name}/signup", "POST"),
            ("/activities/{activity_name}/unregister", "DELETE"),
        ):
            dependencies = routes[route_key].dependant.dependencies
            self.assertIn(
                app_module.authenticate_teacher,
                [dependency.call for dependency in dependencies],
            )

    def test_teacher_authentication_accepts_configured_credentials_only(self):
        self.write_teacher_accounts({"coach": "test-password"})
        credentials = HTTPBasicCredentials(
            username="coach",
            password="test-password",
        )

        self.assertEqual(app_module.authenticate_teacher(credentials), "coach")

        with self.assertRaises(HTTPException) as error:
            app_module.authenticate_teacher(
                HTTPBasicCredentials(username="coach", password="incorrect"),
            )
        self.assertEqual(error.exception.status_code, 401)

    def test_missing_teacher_credentials_are_rejected(self):
        with self.assertRaises(HTTPException) as error:
            app_module.authenticate_teacher(None)

        self.assertEqual(error.exception.status_code, 401)

    def test_missing_or_invalid_teacher_configuration_is_reported(self):
        with self.assertRaises(HTTPException) as missing_error:
            app_module.authenticate_teacher(
                HTTPBasicCredentials(username="coach", password="test-password"),
            )
        self.assertEqual(missing_error.exception.status_code, 503)

        app_module.teachers_file.write_text("{", encoding="utf-8")
        with self.assertRaises(HTTPException) as invalid_error:
            app_module.authenticate_teacher(
                HTTPBasicCredentials(username="coach", password="test-password"),
            )
        self.assertEqual(invalid_error.exception.status_code, 503)


if __name__ == "__main__":
    unittest.main()
