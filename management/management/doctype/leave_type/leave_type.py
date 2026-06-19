import frappe
from frappe.model.document import Document

class LeaveType(Document):

    def validate(self):
        self.validate_allowed_days()
        self.validate_duplicate()

    def validate_allowed_days(self):
        if self.allowed_days is not None and self.allowed_days <= 0:
            frappe.throw(
                "Allowed Days must be greater than <b>0</b>.",
                title="Invalid Days"
            )

    def validate_duplicate(self):
        existing = frappe.db.exists(
            "Leave Type",
            {
                "leave_name": self.leave_name,
                "name": ["!=", self.name]
            }
        )
        if existing:
            frappe.throw(
                f"Leave Type <b>{self.leave_name}</b> already exists.",
                title="Duplicate Leave Type"
            )

    def after_insert(self):
        frappe.msgprint(
            f"Leave Type <b>{self.leave_name}</b> created with "
            f"<b>{self.allowed_days}</b> allowed days per year.",
            indicator="green",
            alert=True
        )
