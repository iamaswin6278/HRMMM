import frappe
from frappe.model.document import Document
from frappe.utils import flt

class SalaryStructure(Document):

    def validate(self):
        self.validate_one_per_employee()
        self.validate_percentages()
        self.validate_salary()

    def validate_one_per_employee(self):
        existing = frappe.db.exists(
            "Salary Structure",
            {
                "employee": self.employee,
                "name": ["!=", self.name]
            }
        )

        if existing:
            frappe.throw(
                f"A Salary Structure <b>{existing}</b> already exists for "
                f"<b>{self.employee_name}</b>.<br>"
                f"Please update the existing one instead of creating a new one.",
                title="Duplicate Salary Structure"
            )

    def validate_percentages(self):
        pf = flt(self.pf_percent)
        tax = flt(self.tax_percent)
        hra = flt(self.hra_percent)
        da = flt(self.da_percent)

        total_deduction = pf + tax

        if total_deduction >= 100:
            frappe.throw(
                "Total deduction cannot be 100% or more.",
                title="Invalid Percentages"
            )

        if (hra + da) > 200:
            frappe.throw(
                "HRA + DA combined cannot exceed 200%.",
                title="Invalid Percentages"
            )

    def validate_salary(self):
        if flt(self.basic_salary) <= 0:
            frappe.throw(
                "Basic Salary must be greater than <b>0</b>.",
                title="Invalid Salary"
            )

    def after_insert(self):
        frappe.msgprint(
            f"Salary Structure assigned to <b>{self.employee_name}</b> successfully.",
            indicator="green",
            alert=True
        )
