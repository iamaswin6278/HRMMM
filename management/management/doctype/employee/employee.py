import frappe
import secrets
import string
from frappe.model.document import Document
from frappe.utils import nowdate, getdate
from frappe.utils.password import update_password

class Employee(Document):

    def validate(self):
        self.validate_email()
        self.validate_phone()
        self.validate_salary()
        self.validate_joining_date()

    def validate_email(self):
        if self.email:
            if "@" not in self.email or "." not in self.email:
                frappe.throw(
                    "Please enter a valid <b>Email</b> address.",
                    title="Invalid Email"
                )

    def validate_phone(self):
        if self.phone:
            phone_clean = self.phone.replace("+", "").replace("-", "").replace(" ", "")
            if not phone_clean.isdigit():
                frappe.throw(
                    "Phone number must contain only digits.",
                    title="Invalid Phone"
                )
            if len(phone_clean) < 10 or len(phone_clean) > 15:
                frappe.throw(
                    "Phone number must be between 10 and 15 digits.",
                    title="Invalid Phone"
                )

    def validate_salary(self):
        if self.basic_salary is not None and self.basic_salary <= 0:
            frappe.throw(
                "Basic Salary must be greater than <b>0</b>.",
                title="Invalid Salary"
            )
    def after_insert(self):
        frappe.msgprint(
            f"Employee <b>{self.employee_name}</b> created with ID: <b>{self.name}</b>",
            indicator="green",
            alert=True
        )

    def on_update(self):
        # If status changed to Inactive, log it
        if self.status == "Inactive":
            frappe.logger().info(
                f"Employee {self.name} - {self.employee_name} marked as Inactive."
            )

    def validate(self):
    	if getdate(self.joining_date) > getdate():
       	 	frappe.throw("Joining Date cannot be a future date")
            
def after_insert(self):
        """Automatically create a portal User when an Employee is added."""
        if self.email and not self.user_id:
            try:
                self.create_portal_user()
            except Exception as e:
                frappe.log_error(
                    title="Employee Portal User Creation Failed",
                    message=f"Employee: {self.name}\nError: {str(e)}"
                )

def create_portal_user(self):
    """Create a User account and email login credentials."""
    if frappe.db.exists("User", self.email):
        self.db_set("user_id", self.email)
        frappe.db.commit()
        return

    alphabet = string.ascii_letters + string.digits + "!@#$%"
    temp_password = ''.join(secrets.choice(alphabet) for _ in range(12))

    name_parts = (self.employee_name or "Employee").strip().split()
    first_name = name_parts[0]
    last_name = " ".join(name_parts[1:]) if len(name_parts) > 1 else ""

    user = frappe.get_doc({
        "doctype": "User",
        "email": self.email,
        "first_name": first_name,
        "last_name": last_name,
        "username": self.email.split("@")[0],
        "send_welcome_email": 0,
        "user_type": "System User",
        "enabled": 1,
        "roles": [{"role": "Employee Self Service"}]
    })
    user.flags.ignore_permissions = True
    user.insert(ignore_permissions=True)

    update_password(user.name, temp_password)
    
    # 🔒 NEW — force password change on first login
    frappe.db.set_value("User", user.name, "force_password_reset", 1)

    self.db_set("user_id", user.name)
    frappe.db.commit()
    self._send_welcome_email(temp_password)

def _send_welcome_email(self, temp_password):
        """Send login credentials via email."""
        try:
            frappe.sendmail(
                recipients=[self.email],
                subject="🎉 Welcome to HR Portal — Your Login Credentials",
                message=f"""
                    <div style="font-family: Arial, sans-serif; max-width: 600px;">
                        <h2 style="color: #2563eb;">Welcome, {self.employee_name}! 👋</h2>
                        <p>Your HR Portal account has been created successfully.</p>

                        <table style="border-collapse: collapse; margin: 20px 0; width: 100%;">
                            <tr style="background: #f3f4f6;">
                                <td style="padding: 12px; border: 1px solid #e5e7eb;"><b>Employee ID</b></td>
                                <td style="padding: 12px; border: 1px solid #e5e7eb;">{self.name}</td>
                            </tr>
                            <tr>
                                <td style="padding: 12px; border: 1px solid #e5e7eb;"><b>Username / Email</b></td>
                                <td style="padding: 12px; border: 1px solid #e5e7eb;">{self.email}</td>
                            </tr>
                            <tr style="background: #f3f4f6;">
                                <td style="padding: 12px; border: 1px solid #e5e7eb;"><b>Temporary Password</b></td>
                                <td style="padding: 12px; border: 1px solid #e5e7eb;">
                                    <code style="background: #fef3c7; padding: 4px 8px; border-radius: 4px;">{temp_password}</code>
                                </td>
                            </tr>
                            <tr>
                                <td style="padding: 12px; border: 1px solid #e5e7eb;"><b>Department</b></td>
                                <td style="padding: 12px; border: 1px solid #e5e7eb;">{self.department or '—'}</td>
                            </tr>
                        </table>

                        <div style="background: #fef3c7; border-left: 4px solid #f59e0b; padding: 12px; margin: 20px 0;">
                            ⚠️ <b>Important:</b> Please change your password after your first login.
                        </div>

                        <p>Regards,<br><b>HR Department</b></p>
                    </div>
                """
            )
        except Exception as e:
            frappe.log_error(
                title="Employee Welcome Email Failed",
                message=f"Employee: {self.name}\nError: {str(e)}"
            )

def on_trash(self):
        """When an Employee is deleted, disable (don't delete) the linked User."""
        if self.user_id and frappe.db.exists("User", self.user_id):
            try:
                frappe.db.set_value("User", self.user_id, "enabled", 0)
                frappe.db.commit()
            except Exception:
                pass