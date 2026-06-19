import frappe


ROLES = [
    {"role_name": "HR Manager", "desk_access": 1},
    {"role_name": "HR User", "desk_access": 1},
    {"role_name": "Employee Self Service", "desk_access": 1},
]


def create_hr_roles():
    """Create HR Portal roles. Idempotent — safe to run multiple times."""
    for r in ROLES:
        if not frappe.db.exists("Role", r["role_name"]):
            doc = frappe.get_doc({
                "doctype": "Role",
                "role_name": r["role_name"],
                "desk_access": r["desk_access"]
            })
            doc.insert(ignore_permissions=True)
            print(f"  ✅ Created role: {r['role_name']}")
        else:
            print(f"  ⏭️  Role already exists: {r['role_name']}")

    frappe.db.commit()
    print("\n✅ Roles setup complete.\n")