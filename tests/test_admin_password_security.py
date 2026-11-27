import unittest
import base64

from fastapi import FastAPI
from fastapi.testclient import TestClient
from passlib.context import CryptContext
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool
from Crypto.Cipher import PKCS1_v1_5
from Crypto.PublicKey import RSA

from app.backstage.api.auth import router
from app.core.database import Base, get_db
from app.models import User
from app.core.security import get_public_key


pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
CURRENT_PASSWORD = "test-only-admin-current"
NEW_PASSWORD = "-".join(["test", "only", "rotated", "2026"])
INITIAL_PASSWORD = "-".join(["test", "only", "initial", "2026"])


class AdminPasswordSecurityTests(unittest.TestCase):
    def setUp(self):
        self.engine = create_engine(
            "sqlite://",
            connect_args={"check_same_thread": False},
            poolclass=StaticPool,
        )
        Base.metadata.create_all(bind=self.engine)
        self.Session = sessionmaker(bind=self.engine, autoflush=False, autocommit=False)
        self.db = self.Session()
        self.app = FastAPI()
        self.app.include_router(router, prefix="/api/v1/backstage/auth")

        def override_get_db():
            try:
                yield self.db
            finally:
                pass

        self.app.dependency_overrides[get_db] = override_get_db
        self.client = TestClient(self.app)

    def tearDown(self):
        self.client.close()
        self.db.close()
        self.engine.dispose()

    def create_admin(self, password=CURRENT_PASSWORD):
        user = User(
            username="admin",
            password_hash=pwd_context.hash(password),
            avatar="",
        )
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def login_token(self, user, password=CURRENT_PASSWORD):
        response = self.client.post(
            "/api/v1/backstage/auth/login",
            json={"username": user.username, "password": password},
        )
        self.assertEqual(response.status_code, 200)
        return response.json()["data"]["token"]

    def encrypt_password(self, password):
        public_key = RSA.import_key(get_public_key().encode("utf-8"))
        encrypted = PKCS1_v1_5.new(public_key).encrypt(password.encode("utf-8"))
        return base64.b64encode(encrypted).decode("ascii")

    def test_change_password_requires_matching_identity_and_current_password(self):
        user = self.create_admin()
        token = self.login_token(user, CURRENT_PASSWORD)
        payload = {
            "currentPassword": self.encrypt_password("wrong-current-password"),
            "newPassword": self.encrypt_password(NEW_PASSWORD),
        }

        response = self.client.post(
            "/api/v1/backstage/auth/change-password",
            json=payload,
            headers={"Authorization": f"Bearer {token}"},
        )

        self.assertEqual(response.status_code, 401)
        self.assertTrue(pwd_context.verify(CURRENT_PASSWORD, user.password_hash))

    def test_change_password_rejects_short_password(self):
        user = self.create_admin()
        token = self.login_token(user)

        response = self.client.post(
            "/api/v1/backstage/auth/change-password",
            json={"currentPassword": self.encrypt_password(CURRENT_PASSWORD), "newPassword": self.encrypt_password("short")},
            headers={"Authorization": f"Bearer {token}"},
        )

        self.assertEqual(response.status_code, 422)
        self.assertTrue(pwd_context.verify(CURRENT_PASSWORD, user.password_hash))

    def test_change_password_rejects_plaintext_values(self):
        self.create_admin()
        user = self.db.query(User).filter(User.username == "admin").one()
        token = self.login_token(user)

        response = self.client.post(
            "/api/v1/backstage/auth/change-password",
            json={"currentPassword": CURRENT_PASSWORD, "newPassword": NEW_PASSWORD},
            headers={"Authorization": f"Bearer {token}"},
        )

        self.assertEqual(response.status_code, 400)
        self.assertTrue(pwd_context.verify(CURRENT_PASSWORD, user.password_hash))

    def test_change_password_updates_hash_after_current_password_verification(self):
        user = self.create_admin()
        original_hash = user.password_hash
        token = self.login_token(user)

        response = self.client.post(
            "/api/v1/backstage/auth/change-password",
            json={
                "currentPassword": self.encrypt_password(CURRENT_PASSWORD),
                "newPassword": self.encrypt_password(NEW_PASSWORD),
            },
            headers={"Authorization": f"Bearer {token}"},
        )

        self.db.refresh(user)
        self.assertEqual(response.status_code, 200)
        self.assertNotEqual(user.password_hash, original_hash)
        self.assertTrue(pwd_context.verify(NEW_PASSWORD, user.password_hash))
        old_login = self.client.post(
            "/api/v1/backstage/auth/login",
            json={"username": "admin", "password": CURRENT_PASSWORD},
        )
        new_login = self.client.post(
            "/api/v1/backstage/auth/login",
            json={"username": "admin", "password": NEW_PASSWORD},
        )
        self.assertEqual(old_login.status_code, 401)
        self.assertEqual(new_login.status_code, 200)

    def test_startup_keeps_existing_admin_password(self):
        from app.backstage.auth_service import initialize_admin_account

        user = self.create_admin()
        original_hash = user.password_hash

        initialize_admin_account(self.db, initial_password=INITIAL_PASSWORD)

        self.db.refresh(user)
        self.assertEqual(user.password_hash, original_hash)
        self.assertTrue(pwd_context.verify(CURRENT_PASSWORD, user.password_hash))

    def test_first_admin_requires_configured_initial_password(self):
        from app.backstage.auth_service import initialize_admin_account

        with self.assertRaisesRegex(ValueError, "INITIAL_ADMIN_PASSWORD"):
            initialize_admin_account(self.db, initial_password=None)
        self.assertIsNone(self.db.query(User).filter(User.username == "admin").first())

    def test_first_admin_uses_configured_initial_password(self):
        from app.backstage.auth_service import initialize_admin_account

        initialize_admin_account(self.db, initial_password=INITIAL_PASSWORD)
        user = self.db.query(User).filter(User.username == "admin").one()

        self.assertTrue(pwd_context.verify(INITIAL_PASSWORD, user.password_hash))
        self.assertFalse(pwd_context.verify("admin", user.password_hash))

    def test_change_password_rejects_missing_or_other_user_token(self):
        user = self.create_admin()
        payload = {
            "currentPassword": self.encrypt_password(CURRENT_PASSWORD),
            "newPassword": self.encrypt_password(NEW_PASSWORD),
        }

        missing = self.client.post("/api/v1/backstage/auth/change-password", json=payload)
        mismatched = self.client.post(
            "/api/v1/backstage/auth/change-password",
            json=payload,
            headers={"Authorization": "Bearer invalid-user-token"},
        )

        self.assertEqual(missing.status_code, 401)
        self.assertEqual(mismatched.status_code, 401)
        self.assertTrue(pwd_context.verify(CURRENT_PASSWORD, user.password_hash))


if __name__ == "__main__":
    unittest.main()
