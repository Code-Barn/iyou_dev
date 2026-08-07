from django.contrib.auth.models import User
from mozilla_django_oidc.auth import OIDCAuthenticationBackend


class MyOIDCAuthenticationBackend(OIDCAuthenticationBackend):
    """Passwordless OIDC backend mapping the root DID ``sub`` claim 1:1 to
    ``User.username``.
    """

    def create_user(self, claims):
        user = super().create_user(claims)
        self._sync_did(user, claims)
        return user

    def update_user(self, user, claims):
        user = super().update_user(user, claims)
        self._sync_did(user, claims)
        return user

    def filter_users_by_claims(self, claims):
        sub = claims.get("sub")
        if not sub:
            return User.objects.none()
        return User.objects.filter(username=sub)

    def _sync_did(self, user, claims):
        sub = claims.get("sub")
        if sub:
            user.username = sub
        user.set_unusable_password()
        user.save(update_fields=["username", "password"])
        return user
