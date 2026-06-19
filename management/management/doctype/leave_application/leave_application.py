import frappe
from frappe.model.document import Document
from frappe.utils import date_diff, getdate, today

class LeaveApplication(Document):

    def validate(self):
        self.validate_dates()
        self.calculate_total_days()
        self.validate_leave_balance()
        self.validate_overlapping_leaves()

    # ─── Date Validations ───────────────────────────────────────────────────────

    def validate_dates(self):
        if not self.from_date or not self.to_date:
            frappe.throw("Please set both <b>From Date</b> and <b>To Date</b>.")

        if getdate(self.from_date) > getdate(self.to_date):
            frappe.throw(
                "<b>From Date</b> cannot be after <b>To Date</b>.",
                title="Invalid Dates"
            )

    def calculate_total_days(self):
        if self.from_date and self.to_date:
            self.total_days = date_diff(self.to_date, self.from_date) + 1

    # ─── Leave Balance Check ─────────────────────────────────────────────────────

    def validate_leave_balance(self):
        allowed = frappe.db.get_value(
            "Leave Type", self.leave_type, "allowed_days"
        )
        if not allowed:
            return

        # Total approved leaves this year for same type (excluding self)
        used = frappe.db.sql("""
            SELECT COALESCE(SUM(total_days), 0)
            FROM `tabLeave Application`
            WHERE
                employee   = %s
                AND leave_type = %s
                AND status     = 'Approved'
                AND YEAR(from_date) = YEAR(CURDATE())
                AND name != %s
        """, (self.employee, self.leave_type, self.name or ""))[0][0]

        remaining = allowed - used
        if (self.total_days or 0) > remaining:
            frappe.throw(
                f"Insufficient leave balance for <b>{self.leave_type}</b>.<br>"
                f"Allowed: <b>{allowed}</b> days | "
                f"Used: <b>{int(used)}</b> days | "
                f"Remaining: <b>{int(remaining)}</b> days | "
                f"Requested: <b>{self.total_days}</b> days.",
                title="Insufficient Leave Balance"
            )

    # ─── Overlapping Leave Check ─────────────────────────────────────────────────

    def validate_overlapping_leaves(self):
        overlap = frappe.db.sql("""
            SELECT name, from_date, to_date, leave_type
            FROM `tabLeave Application`
            WHERE
                employee = %s
                AND status NOT IN ('Rejected')
                AND name != %s
                AND (
                    (from_date BETWEEN %s AND %s)
                    OR (to_date BETWEEN %s AND %s)
                    OR (%s BETWEEN from_date AND to_date)
                )
        """, (
            self.employee, self.name or "",
            self.from_date, self.to_date,
            self.from_date, self.to_date,
            self.from_date
        ), as_dict=True)

        if overlap:
            o = overlap[0]
            frappe.throw(
                f"Leave overlaps with an existing application <b>{o.name}</b> "
                f"({o.leave_type}) from <b>{o.from_date}</b> to <b>{o.to_date}</b>.",
                title="Overlapping Leave"
            )

    # ─── On Submit ───────────────────────────────────────────────────────────────

    def on_submit(self):
        self.db_set("status", "Pending")
        self.notify_hr_manager()

    def notify_hr_manager(self):
        hr_users = frappe.get_all(
            "Has Role",
            filters={"role": "HR Manager"},
            fields=["parent"]
        )
        recipients = [
            u.parent for u in hr_users
            if frappe.db.get_value("User", u.parent, "enabled")
        ]

        if not recipients:
            return

        frappe.sendmail(
            recipients=recipients,
            subject=f"[Leave Request] {self.employee_name} applied for {self.leave_type}",
            message=f"""
                <p>Dear HR Manager,</p>
                <p>A new leave application has been submitted and is awaiting your approval.</p>
                <table border="0" cellpadding="6" style="font-family:Arial;font-size:14px;">
                    <tr><td><b>Employee</b></td><td>{self.employee_name} ({self.employee})</td></tr>
                    <tr><td><b>Leave Type</b></td><td>{self.leave_type}</td></tr>
                    <tr><td><b>From</b></td><td>{self.from_date}</td></tr>
                    <tr><td><b>To</b></td><td>{self.to_date}</td></tr>
                    <tr><td><b>Days</b></td><td>{self.total_days}</td></tr>
                    <tr><td><b>Reason</b></td><td>{self.reason or 'Not provided'}</td></tr>
                </table>
                <br>
                <a href="{frappe.utils.get_url()}/app/leave-application/{self.name}">
                    Click here to Review
                </a>
                <br><br>
                <p>Regards,<br>HR System</p>
            """
        )

    # ─── On Cancel ───────────────────────────────────────────────────────────────

    def on_cancel(self):
        self.db_set("status", "Draft")


# ─── Whitelisted API — Called from Client Script ──────────────────────────────

@frappe.whitelist()
def approve_or_reject(doc_name, action):
    """
    Called from Leave Application client script buttons.
    action = 'Approved' or 'Rejected'
    """
    doc = frappe.get_doc("Leave Application", doc_name)

    if doc.status not in ("Pending",):
        frappe.throw(f"Cannot {action} a leave that is already <b>{doc.status}</b>.")

    doc.db_set("status", action)

    # Notify employee
    employee_email = frappe.db.get_value("Employee", doc.employee, "email")
    if employee_email:
        color  = "green" if action == "Approved" else "red"
        frappe.sendmail(
            recipients=[employee_email],
            subject=f"Your Leave Application has been {action}",
            message=f"""
                <p>Dear <b>{doc.employee_name}</b>,</p>
                <p>Your leave application has been
                    <b style="color:{color}">{action}</b>.
                </p>
                <table border="0" cellpadding="6" style="font-family:Arial;font-size:14px;">
                    <tr><td><b>Leave Type</b></td><td>{doc.leave_type}</td></tr>
                    <tr><td><b>From</b></td><td>{doc.from_date}</td></tr>
                    <tr><td><b>To</b></td><td>{doc.to_date}</td></tr>
                    <tr><td><b>Days</b></td><td>{doc.total_days}</td></tr>
                </table>
                <br>
                <p>Regards,<br>HR Team</p>
            """
        )

    frappe.msgprint(
        f"Leave <b>{action}</b> successfully. Notification sent to employee.",
        indicator="green",
        alert=True
    )

    return action
