"""
AI Judge System — Permission Manager
Ruxsatlar va rol asosida kirish nazorati (RBAC)
"""
from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, List, Optional, Set

class Permission(Enum):
    VIEW_CASE        = "view_case"
    CREATE_CASE      = "create_case"
    EDIT_CASE        = "edit_case"
    DELETE_CASE      = "delete_case"
    ADD_EVIDENCE     = "add_evidence"
    VIEW_EVIDENCE    = "view_evidence"
    VERIFY_EVIDENCE  = "verify_evidence"
    VIEW_VERDICT     = "view_verdict"
    CREATE_VERDICT   = "create_verdict"
    MANAGE_USERS     = "manage_users"
    VIEW_MEDIA       = "view_media"
    UPLOAD_MEDIA     = "upload_media"
    ACCESS_CAMERA    = "access_camera"
    VIEW_LOGS        = "view_logs"
    ADMIN            = "admin"

ROLE_PERMISSIONS: Dict[str, Set[Permission]] = {
    "admin": set(Permission),
    "judge": {
        Permission.VIEW_CASE, Permission.VIEW_EVIDENCE,
        Permission.VIEW_VERDICT, Permission.CREATE_VERDICT,
        Permission.VIEW_MEDIA, Permission.VIEW_LOGS,
    },
    "analyst": {
        Permission.VIEW_CASE, Permission.CREATE_CASE, Permission.EDIT_CASE,
        Permission.ADD_EVIDENCE, Permission.VIEW_EVIDENCE, Permission.VERIFY_EVIDENCE,
        Permission.VIEW_VERDICT, Permission.VIEW_MEDIA, Permission.UPLOAD_MEDIA,
    },
    "investigator": {
        Permission.VIEW_CASE, Permission.CREATE_CASE,
        Permission.ADD_EVIDENCE, Permission.VIEW_EVIDENCE,
        Permission.VIEW_MEDIA, Permission.UPLOAD_MEDIA, Permission.ACCESS_CAMERA,
    },
    "viewer": {
        Permission.VIEW_CASE, Permission.VIEW_EVIDENCE, Permission.VIEW_VERDICT,
    },
}

@dataclass
class User:
    user_id: str
    username: str
    role: str
    extra_permissions: Set[Permission] = field(default_factory=set)
    denied_permissions: Set[Permission] = field(default_factory=set)

class PermissionManager:
    """RBAC — Rol asosida kirish nazorati"""
    def __init__(self):
        self._users: Dict[str, User] = {}

    def register(self, user_id: str, username: str, role: str) -> User:
        user = User(user_id=user_id, username=username, role=role)
        self._users[user_id] = user
        return user

    def can(self, user_id: str, permission: Permission) -> bool:
        user = self._users.get(user_id)
        if not user:
            return False
        if permission in user.denied_permissions:
            return False
        role_perms = ROLE_PERMISSIONS.get(user.role, set())
        return permission in role_perms or permission in user.extra_permissions

    def require(self, user_id: str, permission: Permission):
        if not self.can(user_id, permission):
            raise PermissionError(f"Ruxsat yo'q: {permission.value}")

    def grant(self, user_id: str, permission: Permission):
        user = self._users.get(user_id)
        if user:
            user.extra_permissions.add(permission)

    def revoke(self, user_id: str, permission: Permission):
        user = self._users.get(user_id)
        if user:
            user.denied_permissions.add(permission)
            user.extra_permissions.discard(permission)

    def get_permissions(self, user_id: str) -> Set[Permission]:
        user = self._users.get(user_id)
        if not user:
            return set()
        base = ROLE_PERMISSIONS.get(user.role, set())
        return (base | user.extra_permissions) - user.denied_permissions
