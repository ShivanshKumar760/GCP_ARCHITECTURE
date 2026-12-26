import jwt
from django.conf import settings
from django.contrib.auth import get_user_model
from rest_framework.test import APITestCase

from .jwt_utils import create_access_token, decode_access_token, TokenError

User = get_user_model()
PASSWORD = "correct-horse-battery"


class AuthTests(APITestCase):
    def register(self, username="ada", password=PASSWORD):
        return self.client.post("/api/auth/register/", {"username": username, "password": password}, format="json")

    def login(self, username="ada", password=PASSWORD):
        return self.client.post("/api/auth/login/", {"username": username, "password": password}, format="json")

    def test_register_then_login_returns_token(self):
        r = self.register()
        self.assertEqual(r.status_code, 201)
        self.assertNotIn("password", r.json())

        r = self.login()
        self.assertEqual(r.status_code, 200)
        body = r.json()
        self.assertEqual(body["token_type"], "Bearer")
        self.assertEqual(decode_access_token(body["access_token"])["sub"], str(body["user"]["id"]))

    def test_password_is_hashed(self):
        self.register()
        self.assertNotEqual(User.objects.get(username="ada").password, PASSWORD)

    def test_duplicate_username_rejected_case_insensitive(self):
        self.register("ada")
        self.assertEqual(self.register("ADA").status_code, 400)

    def test_weak_passwords_rejected(self):
        self.assertEqual(self.register("bob", "short").status_code, 400)
        self.assertEqual(self.register("bob", "12345678").status_code, 400)

    def test_wrong_password_and_unknown_user_look_the_same(self):
        self.register()
        a = self.login(password="nope-nope-nope")
        b = self.login(username="ghost")
        self.assertEqual(a.status_code, 401)
        self.assertEqual(a.json(), b.json())

    def test_me_requires_token(self):
        self.assertEqual(self.client.get("/api/auth/me/").status_code, 401)

    def test_me_with_token(self):
        self.register()
        token = self.login().json()["access_token"]
        r = self.client.get("/api/auth/me/", HTTP_AUTHORIZATION=f"Bearer {token}")
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["username"], "ada")


class TokenTests(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user("ada", password=PASSWORD)

    def get_me(self, token):
        return self.client.get("/api/auth/me/", HTTP_AUTHORIZATION=f"Bearer {token}")

    def test_expired_token_rejected(self):
        token = create_access_token(self.user.id, minutes=-1)
        r = self.get_me(token)
        self.assertEqual(r.status_code, 401)
        self.assertEqual(r.json()["detail"], "Token has expired")

    def test_token_signed_with_other_secret_rejected(self):
        payload = {"sub": str(self.user.id), "iat": 1, "exp": 9999999999, "type": "access"}
        forged = jwt.encode(payload, "x" * 40, algorithm="HS256")
        self.assertEqual(self.get_me(forged).status_code, 401)

    def test_alg_none_rejected(self):
        payload = {"sub": str(self.user.id), "iat": 1, "exp": 9999999999, "type": "access"}
        forged = jwt.encode(payload, None, algorithm="none")
        self.assertEqual(self.get_me(forged).status_code, 401)

    def test_wrong_token_type_rejected(self):
        payload = {"sub": str(self.user.id), "iat": 1, "exp": 9999999999, "type": "refresh"}
        token = jwt.encode(payload, settings.JWT_SECRET, algorithm="HS256")
        with self.assertRaises(TokenError):
            decode_access_token(token)
        self.assertEqual(self.get_me(token).status_code, 401)

    def test_garbage_and_wrong_scheme_rejected(self):
        self.assertEqual(self.get_me("not.a.jwt").status_code, 401)
        token = create_access_token(self.user.id)
        r = self.client.get("/api/auth/me/", HTTP_AUTHORIZATION=f"Token {token}")
        self.assertEqual(r.status_code, 401)

    def test_deleted_user_token_rejected(self):
        token = create_access_token(self.user.id)
        self.user.delete()
        self.assertEqual(self.get_me(token).status_code, 401)


class NotesTests(APITestCase):
    def setUp(self):
        self.ada = User.objects.create_user("ada", password=PASSWORD)
        self.bob = User.objects.create_user("bob", password=PASSWORD)
        self.ada_h = {"HTTP_AUTHORIZATION": f"Bearer {create_access_token(self.ada.id)}"}
        self.bob_h = {"HTTP_AUTHORIZATION": f"Bearer {create_access_token(self.bob.id)}"}

    def test_notes_need_token(self):
        self.assertEqual(self.client.get("/api/notes/").status_code, 401)
        self.assertEqual(self.client.post("/api/notes/", {"title": "x"}, format="json").status_code, 401)

    def test_create_list_update_delete(self):
        r = self.client.post("/api/notes/", {"title": "Groceries", "content": "milk"}, format="json", **self.ada_h)
        self.assertEqual(r.status_code, 201)
        note_id = r.json()["id"]

        r = self.client.get("/api/notes/", **self.ada_h)
        self.assertEqual([n["title"] for n in r.json()], ["Groceries"])

        r = self.client.patch(f"/api/notes/{note_id}/", {"content": "milk, eggs"}, format="json", **self.ada_h)
        self.assertEqual(r.status_code, 200)
        self.assertEqual(r.json()["content"], "milk, eggs")
        self.assertEqual(r.json()["title"], "Groceries")

        r = self.client.put(f"/api/notes/{note_id}/", {"title": "Shopping", "content": ""}, format="json", **self.ada_h)
        self.assertEqual(r.json()["title"], "Shopping")

        self.assertEqual(self.client.delete(f"/api/notes/{note_id}/", **self.ada_h).status_code, 204)
        self.assertEqual(self.client.get(f"/api/notes/{note_id}/", **self.ada_h).status_code, 404)

    def test_title_is_required(self):
        r = self.client.post("/api/notes/", {"content": "no title"}, format="json", **self.ada_h)
        self.assertEqual(r.status_code, 400)

    def test_users_cannot_see_or_touch_each_others_notes(self):
        r = self.client.post("/api/notes/", {"title": "Secret"}, format="json", **self.ada_h)
        note_id = r.json()["id"]

        self.assertEqual(self.client.get("/api/notes/", **self.bob_h).json(), [])
        self.assertEqual(self.client.get(f"/api/notes/{note_id}/", **self.bob_h).status_code, 404)
        self.assertEqual(
            self.client.patch(f"/api/notes/{note_id}/", {"title": "hacked"}, format="json", **self.bob_h).status_code, 404
        )
        self.assertEqual(self.client.delete(f"/api/notes/{note_id}/", **self.bob_h).status_code, 404)
        # still intact for the owner
        self.assertEqual(self.client.get(f"/api/notes/{note_id}/", **self.ada_h).json()["title"], "Secret")

    def test_health_is_public(self):
        self.assertEqual(self.client.get("/health/").json(), {"status": "ok"})