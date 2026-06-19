import frappe
from frappe.model.document import Document

class Designation(Document):

    def validate(self):
        self.validate_duplicate()

    def validate_duplicate(self):
        existing = frappe.db.exists(
            "Designation",
            {
                "designation_name": self.designation_name,
                "name": ["!=", self.name]
            }
        )
        if existing:
            frappe.throw(
                f"Designation <b>{self.designation_name}</b> already exists.",
                title="Duplicate Designation"
            )

    def after_insert(self):
        frappe.msgprint(
            f"Designation <b>{self.designation_name}</b> created successfully.",
            indicator="green",
            alert=True
        )
