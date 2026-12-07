from unittest import mock

from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

CLAIMS = {
    "sub": "google-123",
    "email": "Ali.Karimov@gmail.com",
    "email_verified": True,
    "name": "Ali Karimov",
    "aud": "web-client.apps.googleusercontent.com",
    "iss": "https://accounts.google.com",
}
URL = "/api/v1/auth/google/"


@mock.patch.dict("os.environ", {"GOOGLE_CLIENT_IDS": "web-client.apps.googleusercontent.com"})
class GoogleAuthTests(APITestCase):
    def _post(self, claims=CLAIMS, **data):
        with mock.patch("apps.accounts.google_auth.verify_id_token", return_value=claims):
            return self.client.post(URL, {"id_token": "t", "language": "en", **data}, format="json")

    def test_new_account_asks_for_username_first(self):
        res = self._post()
        self.assertEqual(res.status_code, 200)
        self.assertTrue(res.data["needs_username"])
        self.assertEqual(res.data["suggested_username"], "Ali.Karimov")
        self.assertFalse(get_user_model().objects.filter(google_sub="google-123").exists())

    def test_username_creates_account_without_password(self):
        res = self._post(username="ali_k")
        self.assertEqual(res.status_code, 201)
        self.assertIn("access", res.data["tokens"])
        user = get_user_model().objects.get(google_sub="google-123")
        self.assertEqual(user.username, "ali_k")
        self.assertEqual(user.email, "ali.karimov@gmail.com")
        self.assertFalse(user.has_usable_password())
        self.assertFalse(res.data["user"]["has_password"])
        # Second sign-in goes straight through.
        again = self._post()
        self.assertEqual(again.status_code, 200)
        self.assertIn("tokens", again.data)

    def test_taken_or_bad_username_is_refused_in_request_language(self):
        get_user_model().objects.create_user(username="ali_k", password="x-Test-123")
        res = self._post(username="ali_k")
        self.assertEqual(res.status_code, 400)
        self.assertEqual(res.data["detail"], "This username is already taken.")
        self.assertEqual(self._post(username="a b").status_code, 400)

    def test_existing_email_is_linked(self):
        user = get_user_model().objects.create_user(
            username="old", email="ali.karimov@gmail.com", password="x-Test-123"
        )
        res = self._post()
        self.assertEqual(res.status_code, 200)
        self.assertIn("tokens", res.data)
        user.refresh_from_db()
        self.assertEqual(user.google_sub, "google-123")

    def test_invalid_token_is_rejected(self):
        res = self._post(claims=None)
        self.assertEqual(res.status_code, 401)

    def test_google_account_can_delete_itself_without_password(self):
        self._post(username="ali_k")
        user = get_user_model().objects.get(google_sub="google-123")
        self.client.force_authenticate(user)
        res = self.client.delete("/api/v1/auth/me/", {}, format="json")
        self.assertIn(res.status_code, (200, 204))
        self.assertFalse(get_user_model().objects.filter(pk=user.pk).exists())


class GoogleAuthOffTests(APITestCase):
    @mock.patch.dict("os.environ", {"GOOGLE_CLIENT_IDS": ""})
    def test_returns_503_when_not_configured(self):
        res = self.client.post(URL, {"id_token": "t"}, format="json", HTTP_ACCEPT_LANGUAGE="ru")
        self.assertEqual(res.status_code, 503)
        self.assertEqual(res.data["detail"], "Вход через Google пока не настроен.")


class LocalizedErrorsTests(APITestCase):
    def test_bad_login_message_follows_accept_language(self):
        res = self.client.post(
            "/api/v1/auth/login/",
            {"identifier": "nobody", "password": "whatever1"},
            format="json",
            HTTP_ACCEPT_LANGUAGE="en",
        )
        self.assertEqual(res.status_code, 401)
        self.assertEqual(res.data["detail"], "Wrong login or password.")
