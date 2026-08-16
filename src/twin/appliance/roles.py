"""Role-based access control and privilege scoping for assisted-living appliance."""

from __future__ import annotations

from enum import Enum
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


class ApplianceRole(str, Enum):
    RESIDENT = "resident"
    FAMILY_CAREGIVER = "family_caregiver"
    CLINICIAN = "clinician"
    DEVICE_ADMINISTRATOR = "device_administrator"


class AppliancePermission(str, Enum):
    VIEW_STATUS = "view_status"
    RECEIVE_NOTIFICATIONS = "receive_notifications"
    PERFORM_DAILY_REVIEW = "perform_daily_review"
    CONFIGURE_NETWORK = "configure_network"
    MODIFY_PRIVACY_ZONES = "modify_privacy_zones"
    AUDIT_LOG_READ = "audit_log_read"
    DEVICE_SHUTDOWN = "device_shutdown"
    CARE_ESCALATION_OVERRIDE = "care_escalation_override"


ROLE_PERMISSIONS_MAP: dict[ApplianceRole, set[AppliancePermission]] = {
    ApplianceRole.RESIDENT: {
        AppliancePermission.VIEW_STATUS,
        AppliancePermission.PERFORM_DAILY_REVIEW,
        AppliancePermission.MODIFY_PRIVACY_ZONES,
        AppliancePermission.DEVICE_SHUTDOWN,
    },
    ApplianceRole.FAMILY_CAREGIVER: {
        AppliancePermission.VIEW_STATUS,
        AppliancePermission.RECEIVE_NOTIFICATIONS,
    },
    ApplianceRole.CLINICIAN: {
        AppliancePermission.VIEW_STATUS,
        AppliancePermission.RECEIVE_NOTIFICATIONS,
        AppliancePermission.CARE_ESCALATION_OVERRIDE,
    },
    ApplianceRole.DEVICE_ADMINISTRATOR: {
        AppliancePermission.VIEW_STATUS,
        AppliancePermission.CONFIGURE_NETWORK,
        AppliancePermission.AUDIT_LOG_READ,
        AppliancePermission.DEVICE_SHUTDOWN,
    },
}


class UserAccount(BaseModel):
    model_config = ConfigDict(extra="forbid")

    user_id: str
    name: str
    role: ApplianceRole
    is_active: bool = True


class ApplianceRBAC:
    """Manages role-based capabilities with revocation and audit verification."""

    def __init__(self) -> None:
        self._accounts: dict[str, UserAccount] = {}

    def register_user(self, user_id: str, name: str, role: ApplianceRole) -> UserAccount:
        acc = UserAccount(user_id=user_id, name=name, role=role, is_active=True)
        self._accounts[user_id] = acc
        return acc

    def revoke_user(self, user_id: str) -> bool:
        if user_id in self._accounts:
            self._accounts[user_id].is_active = False
            return True
        return False

    def check_permission(self, user_id: str, permission: AppliancePermission) -> tuple[bool, str]:
        """Check if user possesses requested permission."""
        acc = self._accounts.get(user_id)
        if not acc:
            return False, f"Unknown user '{user_id}'."
        if not acc.is_active:
            return False, f"User '{user_id}' is deactivated/revoked."

        allowed_perms = ROLE_PERMISSIONS_MAP.get(acc.role, set())
        if permission in allowed_perms:
            return True, f"Permission '{permission.value}' granted to role '{acc.role.value}'."
        return False, f"Permission '{permission.value}' denied for role '{acc.role.value}'."
