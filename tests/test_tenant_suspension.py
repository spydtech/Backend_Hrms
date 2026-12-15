from app.core.config import Settings
from app.models.user import UserRole
from app.services.tenant_access import is_payment_admin, path_allowed_while_suspended


def test_only_admin_roles_keep_payment_access():
    assert is_payment_admin(UserRole.admin)
    assert is_payment_admin(UserRole.company_admin)
    assert is_payment_admin(UserRole.hr_admin)
    assert not is_payment_admin(UserRole.hr)
    assert not is_payment_admin(UserRole.manager)
    assert not is_payment_admin(UserRole.employee)


def test_suspended_admins_limited_to_payment_paths():
    assert path_allowed_while_suspended("/api/v1/billing/invoices")
    assert path_allowed_while_suspended("/api/v1/payments/create-order")
    assert path_allowed_while_suspended("/api/v1/auth/profile")
    assert not path_allowed_while_suspended("/api/v1/auth/register")
    assert not path_allowed_while_suspended("/api/v1/employees")
    assert not path_allowed_while_suspended("/api/v1/payroll/runs")


def test_owner_emails_parse_and_fall_back():
    s = Settings.model_construct(OWNER_NOTIFICATION_EMAILS="a@x.com, b@x.com", SUPER_ADMIN_EMAIL="s@x.com")
    assert s.owner_notification_emails == ["a@x.com", "b@x.com"]
    s = Settings.model_construct(OWNER_NOTIFICATION_EMAILS="", SUPER_ADMIN_EMAIL="s@x.com")
    assert s.owner_notification_emails == ["s@x.com"]
