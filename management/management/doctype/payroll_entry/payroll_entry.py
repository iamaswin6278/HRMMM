import frappe
from frappe.model.document import Document

class PayrollEntry(Document):

    def validate(self):
        self.validate_days()
        self.calculate_leave_days()
        self.validate_duplicate()

    # ─── Validations ─────────────────────────────────────────────────────────────

    def validate_days(self):
        if (self.working_days or 0) <= 0:
            frappe.throw(
                "Working Days must be greater than <b>0</b>.",
                title="Invalid Working Days"
            )
        if (self.present_days or 0) < 0:
            frappe.throw(
                "Present Days cannot be negative.",
                title="Invalid Present Days"
            )
        if (self.present_days or 0) > (self.working_days or 0):
            frappe.throw(
                f"Present Days <b>({self.present_days})</b> cannot exceed "
                f"Working Days <b>({self.working_days})</b>.",
                title="Invalid Present Days"
            )

    def calculate_leave_days(self):
        self.leave_days = (self.working_days or 0) - (self.present_days or 0)

    def validate_duplicate(self):
        existing = frappe.db.exists(
            "Payroll Entry",
            {
                "employee": self.employee,
                "month":    self.month,
                "year":     self.year,
                "name":     ["!=", self.name],
                "docstatus": ["!=", 2]
            }
        )
        if existing:
            frappe.throw(
                f"Payroll already generated for <b>{self.employee_name}</b> "
                f"for <b>{self.month} {self.year}</b>.<br>"
                f"Existing Record: <a href='/app/payroll-entry/{existing}'>{existing}</a>",
                title="Duplicate Payroll"
            )

    # ─── On Submit — Generate Salary Slip ────────────────────────────────────────

    def on_submit(self):
        self.generate_salary_slip()

    def generate_salary_slip(self):
        # 1. Fetch salary structure
        ss = frappe.db.get_value(
            "Salary Structure",
            {"employee": self.employee},
            ["name", "basic_salary", "hra_percent", "da_percent",
             "pf_percent", "tax_percent"],
            as_dict=True
        )

        if not ss:
            frappe.throw(
                f"No Salary Structure found for <b>{self.employee_name}</b>.<br>"
                "Please assign a Salary Structure first before running payroll.",
                title="Salary Structure Missing"
            )

        # 2. Calculate amounts
        working = self.working_days or 1
        present = self.present_days or 0

        per_day_salary   = ss.basic_salary / working
        effective_basic  = round(per_day_salary * present, 2)

        hra   = round(effective_basic * (ss.hra_percent  / 100), 2)
        da    = round(effective_basic * (ss.da_percent   / 100), 2)
        gross = round(effective_basic + hra + da, 2)

        pf        = round(effective_basic * (ss.pf_percent  / 100), 2)
        tax       = round(gross           * (ss.tax_percent / 100), 2)
        deduction = round(pf + tax, 2)

        net_salary = round(gross - deduction, 2)

        # 3. Create Salary Slip
        slip = frappe.new_doc("Salary Slip")
        slip.employee      = self.employee
        slip.payroll_entry = self.name
        slip.month         = self.month
        slip.year          = self.year
        slip.basic_salary  = effective_basic
        slip.hra           = hra
        slip.da            = da
        slip.gross_salary  = gross
        slip.pf            = pf
        slip.tax           = tax
        slip.deduction     = deduction
        slip.net_salary    = net_salary
        slip.insert(ignore_permissions=True)

        # 4. Send email
        self._send_salary_email(slip.name, net_salary, gross, deduction)

        frappe.msgprint(
            f"Salary Slip <b>{slip.name}</b> generated successfully for "
            f"<b>{self.employee_name}</b>.<br>"
            f"Net Salary: <b>₹{net_salary:,.2f}</b>",
            indicator="green",
            title="Salary Slip Generated"
        )

    # ─── On Cancel ───────────────────────────────────────────────────────────────

    def on_cancel(self):
        # Delete linked salary slip if exists
        slips = frappe.get_all(
            "Salary Slip",
            filters={"payroll_entry": self.name},
            fields=["name"]
        )
        for slip in slips:
            frappe.delete_doc("Salary Slip", slip.name, ignore_permissions=True)
            frappe.msgprint(
                f"Linked Salary Slip <b>{slip.name}</b> deleted.",
                indicator="orange",
                alert=True
            )

    # ─── Email Helper ─────────────────────────────────────────────────────────────

    def _send_salary_email(self, slip_name, net_salary, gross, deduction):
        employee_email = frappe.db.get_value("Employee", self.employee, "email")
        if not employee_email:
            return

        frappe.sendmail(
            recipients=[employee_email],
            subject=f"Salary Slip Generated — {self.month} {self.year}",
            message = f"""

                    <div style="font-family: Arial, sans-serif; max-width: 700px; margin: auto; color: #333;">

                    ```
                    <div style="background-color: #1976d2; color: white; padding: 15px; text-align: center;">
                        <h2 style="margin: 0;">Salary Slip Generated</h2>
                    </div>

                    <div style="padding: 20px;">

                        <p>Dear <b>{self.employee_name}</b>,</p>

                        <p>
                            We are pleased to inform you that your salary slip for
                            <b>{self.month} {self.year}</b> has been successfully generated.
                        </p>

                        <h3 style="color:#1976d2;">Employee Details</h3>

                        <table style="width:100%; border-collapse: collapse; margin-bottom:20px;">
                            <tr>
                                <td><b>Employee</b></td>
                                <td>{self.employee_name}</td>
                            </tr>
                            <tr>
                                <td><b>Month</b></td>
                                <td>{self.month} {self.year}</td>
                            </tr>
                        </table>

                        <h3 style="color:#1976d2;">Salary Summary</h3>

                        <table border="1" cellpadding="10"
                            style="width:100%; border-collapse: collapse; text-align:left;">

                            <tr style="background-color:#f5f5f5;">
                                <th>Description</th>
                                <th style="text-align:right;">Amount (₹)</th>
                            </tr>

                            <tr>
                                <td>Gross Salary</td>
                                <td style="text-align:right;">₹ {gross:,.2f}</td>
                            </tr>

                            <tr>
                                <td>Total Deduction</td>
                                <td style="text-align:right;">₹ {deduction:,.2f}</td>
                            </tr>

                            <tr style="background-color:#e8f5e9; font-weight:bold;">
                                <td>Net Salary</td>
                                <td style="text-align:right;">₹ {net_salary:,.2f}</td>
                            </tr>

                        </table>

                        <br>

                        <div style="text-align:center;">
                            <a href="{frappe.utils.get_url()}/app/salary-slip/{slip_name}"
                            style="background:#1976d2;
                                    color:white;
                                    text-decoration:none;
                                    padding:10px 20px;
                                    border-radius:5px;
                                    display:inline-block;">
                                View Salary Slip
                            </a>
                        </div>

                        <br>

                        <p>
                            If you have any questions regarding your salary details,
                            please contact the HR or Accounts department.
                        </p>

                        <p>
                            Thank you for your contribution and dedication.
                        </p>

                        <br>

                        <p>
                            Regards,<br>
                            <b>HR & Accounts Team</b><br>
                            Hospital Management System
                        </p>

                    </div>
                    ```

                    </div>
                    """

        )