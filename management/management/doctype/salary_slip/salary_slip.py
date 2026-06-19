import frappe
from frappe.model.document import Document

class SalarySlip(Document):

    def validate(self):
        self.validate_amounts()
        self.calculate_totals()

    def validate_amounts(self):
        fields = [
            "basic_salary", "hra", "da",
            "gross_salary", "pf", "tax",
            "deduction", "net_salary"
        ]
        for f in fields:
            val = getattr(self, f, None)
            if val is not None and val < 0:
                frappe.throw(
                    f"<b>{f.replace('_', ' ').title()}</b> cannot be negative.",
                    title="Invalid Amount"
                )

    def calculate_totals(self):
        # Recalculate gross and net on every save (safety check)
        basic = self.basic_salary or 0
        hra   = self.hra   or 0
        da    = self.da    or 0
        pf    = self.pf    or 0
        tax   = self.tax   or 0

        self.gross_salary = round(basic + hra + da, 2)
        self.deduction    = round(pf + tax, 2)
        self.net_salary   = round(self.gross_salary - self.deduction, 2)

    def after_insert(self):
        frappe.msgprint(
            f"Salary Slip <b>{self.name}</b> created for "
            f"<b>{self.employee_name}</b> — "
            f"Net Salary: <b>₹{self.net_salary:,.2f}</b>",
            indicator="green",
            alert=True
        )
