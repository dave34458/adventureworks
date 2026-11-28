"""
Roles (RBAC).

There is exactly one global Administrator: a superuser account (the shipped `admin`
account). No "Administrator" group is created.

The other roles are 16 scoped Django groups: Manager, Supervisor, Employee and Admin
for each of the four in-scope departments. Each department gets exactly one report tab:

    Sales      -> Sales
    Marketing  -> Customer Profile
    Finance    -> Revenue and Loss
    Production -> Cost

Apply the groups with:
    python manage.py shell -c "from accounts.roles import ROLES, apply_roles; apply_roles(ROLES, prune=True)"
`prune=True` removes groups that are not in ROLES. Assign users to groups on the in-app
"Manage users" page. The global Administrator can manage every account; Department
Admins manage non-admin accounts assigned to their own department roles. Only the
global Administrator can open the in-app "Group permissions" page and edit groups.

Every role gets its tab's `access_<tab>` permission and read-only access to the tab's
remaining source tables. Managers and Admins also get add/change/delete on `Report`;
Supervisors and Employees have no `Report` permissions. Only the global Administrator
can edit or delete source-table rows.
"""
from django.contrib.auth.models import Group, Permission

DEPARTMENT_TABS = {
    "Sales": "sales",
    "Marketing": "customer-profile",
    "Finance": "revenue-and-loss",
    "Production": "cost",
}

TABLES = {
    "sales": ["SalesOrderHeader", "SalesOrderDetail", "SalesTerritory"],
    "customer-profile": [
        "SalesCustomer", "Person", "PersonBusinessEntity", "PersonAddress",
        "SalesStore", "PersonStateProvince", "PersonCountryRegion",
    ],
    "revenue-and-loss": [
        "ProductionProduct", "ProductionProductSubcategory", "ProductionProductCategory",
    ],
    "cost": [
        "PurchasingPurchaseOrderHeader", "PurchasingPurchaseOrderDetail",
        "PurchasingVendor", "ProductionWorkOrder", "ProductionProductCostHistory",
        "ProductionScrapReason",
    ],
}

ROLE_KINDS = ("Manager", "Supervisor", "Employee", "Admin")


def _scope(tab, kind):
    if kind == "Manager":
        return {"tabs": [tab], "view": TABLES[tab],
                "add": ["Report"], "change": ["Report"], "delete": ["Report"]}
    if kind == "Supervisor":
        return {"tabs": [tab], "view": TABLES[tab],
                "change": [], "delete": []}
    if kind == "Employee":
        return {"tabs": [tab], "view": [], "change": [], "delete": []}
    if kind == "Admin":
        return {"tabs": [tab], "view": TABLES[tab],
                "add": ["Report"], "change": ["Report"], "delete": ["Report"],
                "manage_users": True}
    raise ValueError(f"unknown role kind: {kind}")


ROLES = {
    f"{department} {kind}": _scope(tab, kind)
    for department, tab in DEPARTMENT_TABS.items()
    for kind in ROLE_KINDS
}

ADMIN_ROLE = "Administrator"
ROLE_CHOICES = [(role, role) for role in ROLES] + [(ADMIN_ROLE, ADMIN_ROLE)]


def department_roles(department, include_admins=True):
    """Groups whose tab permission makes them visible to a department.

    Custom roles are included automatically: a role with `access_sales` belongs to
    Sales, and a role with several access permissions belongs to each of those tabs.
    """
    tab = DEPARTMENT_TABS[department].replace("-", "_")
    groups = Group.objects.filter(permissions__codename=f"access_{tab}")
    if not include_admins:
        groups = groups.exclude(permissions__codename="manage_department_users")
    return groups.order_by("name").distinct()


def role_choices(department=None):
    """Role dropdown choices: one department's roles, or every group for a superuser."""
    if department:
        return [(name, name) for name in department_roles(
            department, include_admins=False).values_list("name", flat=True)]
    names = Group.objects.exclude(name=ADMIN_ROLE).order_by("name").values_list(
        "name", flat=True)
    return [(ADMIN_ROLE, ADMIN_ROLE)] + [(name, name) for name in names]


def apply_roles(roles, prune=False):
    """Create or update one group per role. Returns the group names handled.

    With prune=True, groups whose names are not in `roles` are removed. This is how the
    old department groups are cleaned up; it never touches the Administrator account.
    """
    done = []
    for role, spec in roles.items():
        codenames = [f"access_{tab.replace('-', '_')}" for tab in spec.get("tabs", [])]
        for action in ("view", "add", "change", "delete"):
            codenames += [f"{action}_{name.lower()}" for name in spec.get(action, [])]
        if spec.get("manage_users"):
            codenames.append("manage_department_users")
        found = Permission.objects.filter(
            content_type__app_label__in=("core", "reporting"), codename__in=codenames)
        missing = set(codenames) - set(found.values_list("codename", flat=True))
        if missing:
            raise ValueError(f"{role}: no such permission(s) {sorted(missing)}")
        Group.objects.get_or_create(name=role)[0].permissions.set(found)
        done.append(role)
    if prune:
        Group.objects.exclude(name__in=done).delete()
    return done
