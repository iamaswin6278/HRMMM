import frappe
from frappe.model.document import Document

class Department(Document):

    def validate(self):
        self.validate_duplicate()

    def validate_duplicate(self):
        existing = frappe.db.exists(
            "Department",
            {
                "department_name": self.department_name,
                "name": ["!=", self.name]
            }
        )
        if existing:
            frappe.throw(
                f"Department <b>{self.department_name}</b> already exists.",
                title="Duplicate Department"
            )

    def after_insert(self):
        frappe.msgprint(
            f"Department <b>{self.department_name}</b> created successfully.",
            indicator="green",
            alert=True
        )
