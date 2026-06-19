import frappe
import datetime
from frappe.utils import getdate
from frappe.model.document import Document

class Attendance(Document):

    def validate(self):
        self.validate_duplicate()
        self.validate_future_date()
        self.validate_employee_status()

    def validate_duplicate(self):
        existing = frappe.db.exists(
            "Attendance",
            {
                "employee": self.employee,
                "date": self.date,
                "name": ["!=", self.name]
            }
        )
        if existing:
            frappe.throw(
                f"Attendance already marked for <b>{self.employee_name}</b> "
                f"on <b>{self.date}</b>.<br>"
                f"Existing Record: <a href='/app/attendance/{existing}'>{existing}</a>",
                title="Duplicate Attendance"
            )


    def validate_future_date(self):
    	if self.date and getdate(self.date) > datetime.date.today():
        	frappe.throw(
            		"Cannot mark attendance for a <b>future date</b>.",
            		title="Invalid Date"
        	)

    def validate_employee_status(self):
        status = frappe.db.get_value("Employee", self.employee, "status")
        if status == "Inactive":
            frappe.throw(
                f"Employee <b>{self.employee_name}</b> is currently <b>Inactive</b>. "
                "Cannot mark attendance.",
                title="Inactive Employee"
            )

    def after_insert(self):
        frappe.msgprint(
            f"Attendance marked as <b>{self.status}</b> for "
            f"<b>{self.employee_name}</b> on <b>{self.date}</b>.",
            indicator="green",
            alert=True
        )
