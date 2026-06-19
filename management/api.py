import frappe
from frappe import _
from frappe.utils import today, getdate, date_diff
from frappe.auth import LoginManager


# ─────────────────────────────────────────────────────────────────────────────
#  DASHBOARD
# ─────────────────────────────────────────────────────────────────────────────

@frappe.whitelist(allow_guest=False)
def get_dashboard_stats():
    """Returns all summary cards for the HR dashboard."""
    total_employees = frappe.db.count("Employee", {"status": "Active"})

    present_today = frappe.db.count("Attendance", {
        "date": today(), "status": "Present"
    })
    absent_today = frappe.db.count("Attendance", {
        "date": today(), "status": "Absent"
    })
    pending_leaves = frappe.db.count("Leave Application", {"status": "Pending"})

    total_payroll = frappe.db.sql("""
        SELECT COALESCE(SUM(net_salary), 0)
        FROM `tabSalary Slip`
        WHERE MONTH(creation) = MONTH(CURDATE())
          AND YEAR(creation) = YEAR(CURDATE())
    """)[0][0]

    dept_data = frappe.db.sql("""
        SELECT department, COUNT(*) as count
        FROM `tabEmployee`
        WHERE status = 'Active'
        GROUP BY department
        ORDER BY count DESC
    """, as_dict=True)

    monthly_payroll = frappe.db.sql("""
        SELECT
            MONTHNAME(creation) as month,
            MONTH(creation) as month_num,
            COALESCE(SUM(net_salary), 0) as total
        FROM `tabSalary Slip`
        WHERE YEAR(creation) = YEAR(CURDATE())
        GROUP BY MONTH(creation), MONTHNAME(creation)
        ORDER BY month_num
    """, as_dict=True)

    return {
        "stats": {
            "total_employees": total_employees,
            "present_today":   present_today,
            "absent_today":    absent_today,
            "pending_leaves":  pending_leaves,
            "total_payroll":   float(total_payroll or 0)
        },
        "dept_chart":    dept_data,
        "monthly_chart": monthly_payroll
    }


# ─────────────────────────────────────────────────────────────────────────────
#  EMPLOYEES
# ─────────────────────────────────────────────────────────────────────────────

@frappe.whitelist(allow_guest=False)
def get_employees(search="", department="", status="Active", page=1, page_size=10):
    page      = int(page)
    page_size = int(page_size)
    offset    = (page - 1) * page_size

    filters = []
    if status:
        filters.append(f"status = '{status}'")
    if department:
        filters.append(f"department = '{frappe.db.escape(department)}'")
    if search:
        s = frappe.db.escape(f"%{search}%")
        filters.append(f"(employee_name LIKE {s} OR name LIKE {s} OR email LIKE {s})")

    where = ("WHERE " + " AND ".join(filters)) if filters else ""

    total = frappe.db.sql(f"""
        SELECT COUNT(*) FROM `tabEmployee` {where}
    """)[0][0]

    rows = frappe.db.sql(f"""
        SELECT name, employee_name, department, designation,
               joining_date, email, phone, basic_salary, status
        FROM `tabEmployee`
        {where}
        ORDER BY creation DESC
        LIMIT {page_size} OFFSET {offset}
    """, as_dict=True)

    return {"data": rows, "total": int(total), "page": page, "page_size": page_size}


@frappe.whitelist(allow_guest=False)
def get_employee(employee_id):
    emp = frappe.get_doc("Employee", employee_id)

    attendance_summary = frappe.db.sql("""
        SELECT
            SUM(CASE WHEN status='Present'  THEN 1 ELSE 0 END) as present,
            SUM(CASE WHEN status='Absent'   THEN 1 ELSE 0 END) as absent,
            SUM(CASE WHEN status='Half Day' THEN 1 ELSE 0 END) as half_day
        FROM `tabAttendance`
        WHERE employee = %s AND MONTH(date) = MONTH(CURDATE()) AND YEAR(date) = YEAR(CURDATE())
    """, emp.name, as_dict=True)[0]

    recent_slips = frappe.db.sql("""
        SELECT name, month, year, gross_salary, net_salary
        FROM `tabSalary Slip`
        WHERE employee = %s
        ORDER BY creation DESC LIMIT 3
    """, emp.name, as_dict=True)

    leave_balance = frappe.db.sql("""
        SELECT lt.leave_name, lt.allowed_days,
               COALESCE(SUM(la.total_days), 0) as used
        FROM `tabLeave Type` lt
        LEFT JOIN `tabLeave Application` la
            ON la.leave_type = lt.leave_name
            AND la.employee = %s
            AND la.status = 'Approved'
            AND YEAR(la.from_date) = YEAR(CURDATE())
        GROUP BY lt.leave_name, lt.allowed_days
    """, emp.name, as_dict=True)

    return {
        "employee":          emp.as_dict(),
        "attendance_summary": attendance_summary,
        "recent_slips":      recent_slips,
        "leave_balance":     leave_balance
    }


@frappe.whitelist(allow_guest=False)
def create_employee(data):
    import json
    if isinstance(data, str):
        data = json.loads(data)

    doc = frappe.new_doc("Employee")
    doc.update(data)
    doc.insert(ignore_permissions=True)
    frappe.db.commit()
    return {"name": doc.name, "employee_name": doc.employee_name}


@frappe.whitelist(allow_guest=False)
def update_employee(employee_id, data):
    """Update an existing employee's details."""
    import json
    if isinstance(data, str):
        data = json.loads(data)

    doc = frappe.get_doc("Employee", employee_id)
    allowed_fields = [
        "employee_name", "department", "designation",
        "joining_date", "basic_salary", "email", "phone", "status"
    ]
    for field in allowed_fields:
        if field in data:
            doc.set(field, data[field])
    doc.save(ignore_permissions=True)
    frappe.db.commit()
    return {"name": doc.name, "employee_name": doc.employee_name}


@frappe.whitelist(allow_guest=False)
def delete_employee(employee_id):
    """Delete an employee record."""
    frappe.delete_doc("Employee", employee_id, ignore_permissions=True)
    frappe.db.commit()
    return {"success": True}


# ─────────────────────────────────────────────────────────────────────────────
#  SALARY STRUCTURE
# ─────────────────────────────────────────────────────────────────────────────

@frappe.whitelist(allow_guest=False)
def get_salary_structures(search="", page=1, page_size=20):
    page = int(page)
    page_size = int(page_size)
    offset = (page - 1) * page_size

    filters = []
    if search:
        s = frappe.db.escape(f"%{search}%")
        filters.append(f"(employee_name LIKE {s} OR employee LIKE {s})")

    where = ("WHERE " + " AND ".join(filters)) if filters else ""

    total = frappe.db.sql(f"SELECT COUNT(*) FROM `tabSalary Structure` {where}")[0][0]

    rows = frappe.db.sql(f"""
        SELECT name, employee, employee_name, basic_salary,
               hra_percent, da_percent, pf_percent, tax_percent
        FROM `tabSalary Structure`
        {where}
        ORDER BY creation DESC
        LIMIT {page_size} OFFSET {offset}
    """, as_dict=True)

    return {"data": rows, "total": int(total)}


@frappe.whitelist(allow_guest=False)
def create_salary_structure(data):
    import json
    if isinstance(data, str):
        data = json.loads(data)

    doc = frappe.new_doc("Salary Structure")
    doc.update(data)
    doc.insert(ignore_permissions=True)
    frappe.db.commit()
    return {"name": doc.name, "employee": doc.employee}


@frappe.whitelist(allow_guest=False)
def update_salary_structure(structure_id, data):
    import json
    if isinstance(data, str):
        data = json.loads(data)

    doc = frappe.get_doc("Salary Structure", structure_id)
    allowed = ["employee", "basic_salary", "hra_percent", "da_percent", "pf_percent", "tax_percent"]
    for f in allowed:
        if f in data:
            doc.set(f, data[f])
    doc.save(ignore_permissions=True)
    frappe.db.commit()
    return {"name": doc.name}


@frappe.whitelist(allow_guest=False)
def delete_salary_structure(structure_id):
    frappe.delete_doc("Salary Structure", structure_id, ignore_permissions=True)
    frappe.db.commit()
    return {"success": True}


# ─────────────────────────────────────────────────────────────────────────────
#  DEPARTMENT CRUD
# ─────────────────────────────────────────────────────────────────────────────

@frappe.whitelist(allow_guest=False)
def create_department(name):
    if frappe.db.exists("Department", name):
        frappe.throw(f"Department '{name}' already exists.")
    doc = frappe.new_doc("Department")
    doc.department_name = name
    doc.insert(ignore_permissions=True)
    frappe.db.commit()
    return {"name": doc.name}


@frappe.whitelist(allow_guest=False)
def delete_department(name):
    linked = frappe.db.count("Employee", {"department": name})
    if linked:
        frappe.throw(f"Cannot delete: {linked} employee(s) are in this department.")
    frappe.delete_doc("Department", name, ignore_permissions=True)
    frappe.db.commit()
    return {"success": True}


# ─────────────────────────────────────────────────────────────────────────────
#  DESIGNATION CRUD
# ─────────────────────────────────────────────────────────────────────────────

@frappe.whitelist(allow_guest=False)
def create_designation(name):
    if frappe.db.exists("Designation", name):
        frappe.throw(f"Designation '{name}' already exists.")
    doc = frappe.new_doc("Designation")
    doc.designation_name = name
    doc.insert(ignore_permissions=True)
    frappe.db.commit()
    return {"name": doc.name}


@frappe.whitelist(allow_guest=False)
def delete_designation(name):
    linked = frappe.db.count("Employee", {"designation": name})
    if linked:
        frappe.throw(f"Cannot delete: {linked} employee(s) have this designation.")
    frappe.delete_doc("Designation", name, ignore_permissions=True)
    frappe.db.commit()
    return {"success": True}


# ─────────────────────────────────────────────────────────────────────────────
#  LEAVE TYPE CRUD
# ─────────────────────────────────────────────────────────────────────────────

@frappe.whitelist(allow_guest=False)
def create_leave_type(leave_name, allowed_days):
    if frappe.db.exists("Leave Type", leave_name):
        frappe.throw(f"Leave Type '{leave_name}' already exists.")
    doc = frappe.new_doc("Leave Type")
    doc.leave_name = leave_name
    doc.allowed_days = int(allowed_days)
    doc.insert(ignore_permissions=True)
    frappe.db.commit()
    return {"name": doc.name, "leave_name": doc.leave_name}


@frappe.whitelist(allow_guest=False)
def update_leave_type(leave_name, allowed_days):
    frappe.db.set_value("Leave Type", leave_name, "allowed_days", int(allowed_days))
    frappe.db.commit()
    return {"success": True}


@frappe.whitelist(allow_guest=False)
def delete_leave_type(leave_name):
    linked = frappe.db.count("Leave Application", {"leave_type": leave_name})
    if linked:
        frappe.throw(f"Cannot delete: {linked} leave application(s) use this type.")
    frappe.delete_doc("Leave Type", leave_name, ignore_permissions=True)
    frappe.db.commit()
    return {"success": True}


# ─────────────────────────────────────────────────────────────────────────────
#  ATTENDANCE
# ─────────────────────────────────────────────────────────────────────────────

@frappe.whitelist(allow_guest=False)
def get_attendance(employee="", month="", year="", page=1, page_size=20):
    page   = int(page)
    forced_emp = _current_employee()
    if forced_emp:
        employee = forced_emp
    offset = (page - 1) * int(page_size)

    filters = []
    if employee:
        filters.append(f"employee = '{frappe.db.escape(employee)}'")
    if month and year:
        filters.append(f"MONTH(date) = {int(month)} AND YEAR(date) = {int(year)}")

    where = ("WHERE " + " AND ".join(filters)) if filters else ""

    total = frappe.db.sql(f"SELECT COUNT(*) FROM `tabAttendance` {where}")[0][0]

    rows = frappe.db.sql(f"""
        SELECT name, employee, employee_name, date, status
        FROM `tabAttendance`
        {where}
        ORDER BY date DESC
        LIMIT {int(page_size)} OFFSET {offset}
    """, as_dict=True)

    return {"data": rows, "total": int(total)}


@frappe.whitelist(allow_guest=False)
def mark_attendance(employee, date, status):
    existing = frappe.db.exists("Attendance", {"employee": employee, "date": date})
    if existing:
        frappe.throw(f"Attendance already marked for {date}.")

    doc = frappe.new_doc("Attendance")
    doc.employee = employee
    doc.date     = date
    doc.status   = status
    doc.insert(ignore_permissions=True)
    frappe.db.commit()
    return {"name": doc.name, "status": doc.status}


# ─────────────────────────────────────────────────────────────────────────────
#  LEAVE
# ─────────────────────────────────────────────────────────────────────────────

@frappe.whitelist(allow_guest=False)
def get_leave_applications(status="", employee="", page=1, page_size=10):
    page   = int(page)
    forced_emp = _current_employee()
    if forced_emp:
        employee = forced_emp
    offset = (page - 1) * int(page_size)

    filters = []
    if status:
        filters.append(f"status = '{status}'")
    if employee:
        filters.append(f"employee = '{frappe.db.escape(employee)}'")

    where = ("WHERE " + " AND ".join(filters)) if filters else ""

    total = frappe.db.sql(f"SELECT COUNT(*) FROM `tabLeave Application` {where}")[0][0]

    rows = frappe.db.sql(f"""
        SELECT name, employee, employee_name, leave_type,
               from_date, to_date, total_days, reason, status
        FROM `tabLeave Application`
        {where}
        ORDER BY creation DESC
        LIMIT {int(page_size)} OFFSET {offset}
    """, as_dict=True)

    return {"data": rows, "total": int(total)}


@frappe.whitelist(allow_guest=False)
def apply_leave(employee=None, leave_type=None, from_date=None, to_date=None, reason=""):
    # 🔒 Auto-assign employee for self-service users
    forced_emp = _current_employee()
    if forced_emp:
        employee = forced_emp

    if not employee:
        frappe.throw("Employee is required")
    if not leave_type or not from_date or not to_date:
        frappe.throw("Leave type, from date and to date are required")

    days = date_diff(to_date, from_date) + 1
    doc = frappe.new_doc("Leave Application")
    doc.update({
        "employee": employee,
        "leave_type": leave_type,
        "from_date": from_date,
        "to_date": to_date,
        "total_days": days,
        "reason": reason,
        "status": "Pending"
    })
    doc.insert(ignore_permissions=True)
    frappe.db.commit()
    return {"name": doc.name, "total_days": days}

@frappe.whitelist(allow_guest=False)
def update_leave_status(doc_name, action):
    if action not in ("Approved", "Rejected"):
        frappe.throw("Invalid action.")
    frappe.db.set_value("Leave Application", doc_name, "status", action)
    frappe.db.commit()

    doc = frappe.get_doc("Leave Application", doc_name)
    emp_email = frappe.db.get_value("Employee", doc.employee, "email")
    if emp_email:
        frappe.sendmail(
            recipients=[emp_email],
            subject=f"Leave {action} — {doc.leave_type}",
            message = f"""
                <p>Dear <b>{doc.employee_name}</b>,</p>

                <p>Your leave application has been reviewed.</p>

                <table border="1" cellpadding="8" cellspacing="0" style="border-collapse: collapse;">
                    <tr>
                        <td><b>Leave Type</b></td>
                        <td>{doc.leave_type}</td>
                    </tr>
                    <tr>
                        <td><b>From Date</b></td>
                        <td>{doc.from_date}</td>
                    </tr>
                    <tr>
                        <td><b>To Date</b></td>
                        <td>{doc.to_date}</td>
                    </tr>
                    <tr>
                        <td><b>Status</b></td>
                        <td><b>{action}</b></td>
                    </tr>
                </table>

                <br>

                <p>
                Thank you for using the HR Management System.
                </p>

                <p>
                Regards,<br>
                HR Department
                </p>
                """
        )
    return {"status": action}


# ─────────────────────────────────────────────────────────────────────────────
#  PAYROLL
# ─────────────────────────────────────────────────────────────────────────────

@frappe.whitelist(allow_guest=False)
def get_salary_slips(employee="", month="", year="", page=1, page_size=10):
    page   = int(page)
    forced_emp = _current_employee()
    if forced_emp:
        employee = forced_emp
    offset = (page - 1) * int(page_size)

    filters = []
    if employee:
        filters.append(f"employee = '{frappe.db.escape(employee)}'")
    if month:
        filters.append(f"month = '{month}'")
    if year:
        filters.append(f"year = {int(year)}")

    where = ("WHERE " + " AND ".join(filters)) if filters else ""

    total = frappe.db.sql(f"SELECT COUNT(*) FROM `tabSalary Slip` {where}")[0][0]

    rows = frappe.db.sql(f"""
        SELECT name, employee, employee_name, month, year,
               basic_salary, hra, da, gross_salary,
               pf, tax, deduction, net_salary
        FROM `tabSalary Slip`
        {where}
        ORDER BY creation DESC
        LIMIT {int(page_size)} OFFSET {offset}
    """, as_dict=True)

    return {"data": rows, "total": int(total)}


@frappe.whitelist(allow_guest=False)
def run_payroll(employee, month, year, working_days, present_days):
    import calendar as cal
    working_days  = int(working_days)
    present_days  = int(present_days)
    year          = int(year)

    existing = frappe.db.exists("Payroll Entry", {
        "employee": employee, "month": month,
        "year": year, "docstatus": ["!=", 2]
    })
    if existing:
        frappe.throw(f"Payroll already exists for {month} {year}.")

    pay = frappe.new_doc("Payroll Entry")
    pay.update({
        "employee":     employee,
        "month":        month,
        "year":         year,
        "working_days": working_days,
        "present_days": present_days,
        "leave_days":   working_days - present_days
    })
    pay.insert(ignore_permissions=True)
    pay.submit()
    frappe.db.commit()

    slip = frappe.db.get_value("Salary Slip", {"payroll_entry": pay.name}, "name")
    if slip:
        data = frappe.db.get_value(
            "Salary Slip", slip,
            ["gross_salary", "deduction", "net_salary"], as_dict=True
        )
        return {"payroll_entry": pay.name, "salary_slip": slip, **data}

    return {"payroll_entry": pay.name}


# ─────────────────────────────────────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────────────────────────────────────

@frappe.whitelist(allow_guest=False)
def get_departments():
    return frappe.db.sql("SELECT name FROM `tabDepartment` ORDER BY name", pluck="name")

@frappe.whitelist(allow_guest=False)
def get_designations():
    return frappe.db.sql("SELECT name FROM `tabDesignation` ORDER BY name", pluck="name")

@frappe.whitelist(allow_guest=False)
def get_leave_types():
    return frappe.db.sql(
        "SELECT leave_name, allowed_days FROM `tabLeave Type` ORDER BY leave_name",
        as_dict=True
    )

@frappe.whitelist(allow_guest=False)
def get_active_employees():
    return frappe.db.sql(
        "SELECT name, employee_name, department FROM `tabEmployee` WHERE status='Active' ORDER BY employee_name",
        as_dict=True
    )

# ─────────────────────────────────────────────────────────────────────────────
#  AUTHENTICATION
# ─────────────────────────────────────────────────────────────────────────────

@frappe.whitelist(allow_guest=True)
def login(usr, pwd):
    """Authenticate user and return their profile + role info."""
    try:
        login_manager = LoginManager()
        login_manager.authenticate(user=usr, pwd=pwd)
        login_manager.post_login()
    except frappe.AuthenticationError:
        frappe.local.response["http_status_code"] = 401
        return {"success": False, "message": "Invalid username or password"}

    user = frappe.get_doc("User", frappe.session.user)
    roles = [r.role for r in user.roles]

    employee = frappe.db.get_value(
        "Employee",
        {"user_id": user.name},
        ["name", "employee_name", "department", "designation"],
        as_dict=True
    )

    is_hr = any(r in roles for r in ["HR Manager", "System Manager", "Administrator"])
    is_employee = "Employee Self Service" in roles

    force_pwd_reset = bool(frappe.db.get_value("User", user.name, "force_password_reset"))

    return {
        "success": True,
        "user": user.name,
        "full_name": user.full_name,
        "email": user.email,
        "roles": roles,
        "employee": employee,
        "is_hr": is_hr,
        "is_employee": is_employee,
        "must_change_password": force_pwd_reset,
        "sid": frappe.session.sid
    }


@frappe.whitelist(allow_guest=True)
def logout():
    """Logout the current user."""
    frappe.local.login_manager.logout()
    frappe.db.commit()
    return {"success": True}


@frappe.whitelist()
def get_current_user():
    """Return current logged-in user's profile + roles."""
    user_name = frappe.session.user
    if user_name == "Guest":
        frappe.local.response["http_status_code"] = 401
        frappe.throw("Not authenticated", frappe.AuthenticationError)

    user = frappe.get_doc("User", user_name)
    roles = [r.role for r in user.roles]

    employee = frappe.db.get_value(
        "Employee",
        {"user_id": user.name},
        ["name", "employee_name", "department", "designation"],
        as_dict=True
    )

    is_hr = any(r in roles for r in ["HR Manager", "System Manager", "Administrator"])
    is_employee = "Employee Self Service" in roles
    force_pwd_reset = bool(frappe.db.get_value("User", user.name, "force_password_reset"))

    return {
        "user": user.name,
        "full_name": user.full_name,
        "email": user.email,
        "roles": roles,
        "employee": employee,
        "is_hr": is_hr,
        "is_employee": is_employee,
        "must_change_password": force_pwd_reset
    }

def _current_employee():
    """
    Returns the employee ID linked to the logged-in user.
    HR / Admins return None (so they can query any employee).
    """
    user = frappe.session.user
    if user == "Guest":
        return None

    roles = frappe.get_roles(user)
    if any(r in roles for r in ["HR Manager", "System Manager", "Administrator"]):
        return None  # HR sees all

    return frappe.db.get_value("Employee", {"user_id": user}, "name")

@frappe.whitelist()
def change_password(old_password, new_password):
    """Allow user to change their own password."""
    from frappe.utils.password import check_password, update_password

    user = frappe.session.user
    if user == "Guest":
        frappe.throw("Not authenticated", frappe.AuthenticationError)

    try:
        check_password(user, old_password)
    except frappe.AuthenticationError:
        frappe.throw("Current password is incorrect")

    if len(new_password) < 6:
        frappe.throw("New password must be at least 6 characters")

    update_password(user, new_password)
    
    # 🔓 Clear the force-reset flag
    frappe.db.set_value("User", user, "force_password_reset", 0)
    frappe.db.commit()
    
    return {"success": True, "message": "Password updated successfully"}
@frappe.whitelist()
def get_my_summary():
    """Quick stats for the employee dashboard."""
    emp_id = _current_employee()
    if not emp_id:
        frappe.throw("Not linked to any employee record")

    today_attendance = frappe.db.get_value("Attendance",
        {"employee": emp_id, "date": today()}, "status")

    month_present = frappe.db.count("Attendance", {
        "employee": emp_id, "status": "Present",
        "date": [">=", frappe.utils.get_first_day(today())]
    })

    pending_leaves = frappe.db.count("Leave Application", {
        "employee": emp_id, "status": "Pending"
    })

    last_slip = frappe.db.sql("""
        SELECT name, month, year, net_salary
        FROM `tabSalary Slip`
        WHERE employee = %s
        ORDER BY creation DESC LIMIT 1
    """, emp_id, as_dict=True)

    emp = frappe.db.get_value("Employee", emp_id,
        ["employee_name", "department", "designation", "email", "phone", "joining_date"],
        as_dict=True)

    return {
        "employee_id": emp_id,
        "profile": emp,
        "today_status": today_attendance or "Not Marked",
        "month_present": month_present,
        "pending_leaves": pending_leaves,
        "last_slip": last_slip[0] if last_slip else None
    }

# ─────────────────────────────────────────────────────────────────────────────
#  USER MANAGEMENT (HR only)
# ─────────────────────────────────────────────────────────────────────────────

def _ensure_hr():
    roles = frappe.get_roles(frappe.session.user)
    if not any(r in roles for r in ["HR Manager", "System Manager", "Administrator"]):
        frappe.throw("Only HR can perform this action", frappe.PermissionError)


@frappe.whitelist()
def list_portal_users(search="", page=1, page_size=20):
    """List all users + their HR-related roles."""
    _ensure_hr()
    page = int(page)
    page_size = int(page_size)
    offset = (page - 1) * page_size

    where = "WHERE u.enabled = 1 AND u.name NOT IN ('Guest', 'Administrator')"
    if search:
        s = frappe.db.escape(f"%{search}%")
        where += f" AND (u.full_name LIKE {s} OR u.email LIKE {s})"

    users = frappe.db.sql(f"""
        SELECT u.name, u.full_name, u.email, u.enabled,
               u.last_login, u.user_type
        FROM `tabUser` u
        {where}
        ORDER BY u.creation DESC
        LIMIT {page_size} OFFSET {offset}
    """, as_dict=True)

    for u in users:
        u["roles"] = frappe.db.sql_list(
            "SELECT role FROM `tabHas Role` WHERE parent=%s", u["name"]
        )
        u["employee"] = frappe.db.get_value(
            "Employee", {"user_id": u["name"]}, "name"
        )

    total = frappe.db.sql(f"SELECT COUNT(*) FROM `tabUser` u {where}")[0][0]
    return {"data": users, "total": int(total)}


@frappe.whitelist()
def update_user_roles(user, roles):
    """Update a user's roles."""
    _ensure_hr()
    import json
    if isinstance(roles, str):
        roles = json.loads(roles)

    user_doc = frappe.get_doc("User", user)
    user_doc.set("roles", [])
    for r in roles:
        user_doc.append("roles", {"role": r})
    user_doc.save(ignore_permissions=True)
    frappe.db.commit()
    return {"success": True, "roles": roles}


@frappe.whitelist()
def toggle_user_status(user, enabled):
    """Enable / disable a user."""
    _ensure_hr()
    frappe.db.set_value("User", user, "enabled", int(enabled))
    frappe.db.commit()
    return {"success": True, "enabled": bool(int(enabled))}


@frappe.whitelist()
def reset_user_password(user):
    """Generate a new temp password for a user and email it."""
    _ensure_hr()
    import secrets, string
    from frappe.utils.password import update_password

    alphabet = string.ascii_letters + string.digits + "!@#$%"
    temp_password = ''.join(secrets.choice(alphabet) for _ in range(12))

    update_password(user, temp_password)
    frappe.db.set_value("User", user, "force_password_reset", 1)
    frappe.db.commit()

    user_doc = frappe.get_doc("User", user)
    try:
        frappe.sendmail(
            recipients=[user_doc.email],
            subject="HR Portal — Password Reset",
            message=f"""
                <p>Hi <b>{user_doc.full_name}</b>,</p>
                <p>Your HR Portal password has been reset by an administrator.</p>
                <p><b>Temporary Password:</b>
                  <code style="background:#fef3c7;padding:4px 8px;border-radius:4px;">
                    {temp_password}
                  </code>
                </p>
                <p>Please log in and change your password immediately.</p>
            """
        )
    except Exception:
        pass

    return {"success": True, "temp_password": temp_password}