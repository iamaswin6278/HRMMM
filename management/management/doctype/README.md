# HR Module DocTypes

**App Name:** `management`
**Module:** `Management`
**DocType Group:** HR workflow
**Last Updated:** June 2026

This folder documents the current HR flow used by the app. The flow is centered on payroll generation and the supporting masters that feed it.

## Current Flow

```
Department -> Designation -> Employee -> Attendance -> Leave Type -> Leave Application -> Salary Structure -> Payroll Entry -> Salary Slip
```

## What Each DocType Does

### Department
- Stores department master data used by `Employee`.
- Populates department dropdowns in the frontend and form scripts.

### Designation
- Stores job titles used by `Employee`.
- Keeps employee records consistent across forms and reports.

### Employee
- Stores the core employee profile.
- Links to `Department` and `Designation`.
- Used by attendance, leave, salary structure, and payroll.

### Attendance
- Captures daily status as `Present`, `Absent`, or `Half Day`.
- Prevents duplicate entries for the same employee and date.
- Used to calculate monthly payroll attendance.

### Leave Type
- Stores leave categories such as casual leave and sick leave.
- Provides the allowance used in leave summaries.

### Leave Application
- Stores leave requests with `Pending`, `Approved`, or `Rejected` status.
- Calculates `total_days` from the selected date range.
- Sends a notification email when the status changes.

### Salary Structure
- Stores payroll percentages for one employee.
- Holds `basic_salary`, `hra_percent`, `da_percent`, `pf_percent`, and `tax_percent`.
- Used as the salary base when generating a payroll entry.

### Payroll Entry
- Stores monthly payroll input for one employee.
- Validates working days, present days, and duplicate payrolls.
- Calculates `leave_days` automatically.
- On submit, creates the linked `Salary Slip`.

### Salary Slip
- Stores the generated monthly salary breakdown.
- Holds `basic_salary`, `hra`, `da`, `gross_salary`, `pf`, `tax`, `deduction`, and `net_salary`.
- Generated from `Payroll Entry` and used for printing and emailing.

## Current Behavior

- `Payroll Entry` auto-fills the current month and year in the client script.
- `Payroll Entry` recalculates working days, attendance, and salary preview when employee or month changes.
- `Salary Slip` recalculates gross salary, deductions, and net salary whenever salary fields change.
- Leave approvals send an email to the employee when a leave request is reviewed.
- Payroll submission sends the salary slip email after the slip is created.

## Client Script Flow

### `payroll_entry.js`
- Sets the current year and month for new records.
- Calculates working days for the selected month.
- Fetches attendance for the selected employee and month.
- Shows a live salary preview from the assigned salary structure.
- Adds a `Fetch Attendance` action on saved draft records.

### `salary_slip.js`
- Recomputes salary totals on any field change.
- Adds a `Print Salary Slip` action for saved slips.

## Server Logic

### `payroll_entry.py`
- Validates working days and present days.
- Blocks duplicate payrolls for the same employee, month, and year.
- Creates the salary slip on submit.
- Deletes the linked salary slip when the payroll entry is cancelled.
- Emails the employee after salary slip generation.

### `api.py`
- Exposes read endpoints for dashboard, employees, attendance, leave, payroll, and helper masters.
- Exposes write endpoints for employee creation, attendance marking, leave application, leave approval, and payroll generation.

## Setup Notes

- Keep the app under `management/management/doctype/` so the form scripts stay beside their DocTypes.
- Run `bench --site <site-name> migrate` after changing DocType definitions or client scripts.
- Refresh the desk after editing the scripts so the updated form logic loads.

## Suggested Use

- Create master data first: `Department`, `Designation`, `Leave Type`.
- Add `Employee` records next.
- Mark daily `Attendance` and submit `Leave Application` records as needed.
- Assign a `Salary Structure` per employee.
- Run `Payroll Entry` to generate the matching `Salary Slip`.
| Employee Auto Validate | Employee | Form |
| Attendance Auto Date | Attendance | Form |
| Leave Application Auto Days | Leave Application | Form |
| Salary Structure Live Preview | Salary Structure | Form |
| Payroll Entry Auto Fetch | Payroll Entry | Form |
| Salary Slip Auto Calculate | Salary Slip | Form |

For each:
1. Set **DocType** = (as above)
2. Set **Script Type** = `Form`
3. Paste the corresponding JS section from `all_client_scripts.js`
4. Enable ✅ and Save

---

## 7. Insert Sample Data

### Run in bench console:
```bash
bench --site hr console
```

Paste the entire contents of `insert_sample_data.py` and press Enter.

### What gets created:

| Record | Count | Details |
|--------|-------|---------|
| Departments | 5 | HR, Development, Testing, Sales, Accounts |
| Designations | 6 | Developer, Tester, Team Lead, Manager, HR Officer, Accountant |
| Employees | 5 | Arjun, Priya, Ravi, Sneha, Karthik |
| Leave Types | 3 | Casual (15d), Sick (10d), Earned (18d) |
| Attendance | ~30 | Last 10 working days for 3 employees |
| Leave Applications | 2 | 1 Approved, 1 Pending |
| Salary Structures | 5 | One per employee |
| Payroll Entries | 3 | Current month for 3 employees |
| Salary Slips | 3 | Auto-generated on payroll submit |

### Expected console output:
```
============================================================
  HR MODULE — INSERTING SAMPLE DATA
============================================================

📁 PHASE 1 — Departments
  ✅ Department: HR
  ✅ Department: Development
  ...

👤 PHASE 3 — Employees
  ✅ Employee: Arjun Kumar  → HR-0001
  ✅ Employee: Priya Sharma → HR-0002
  ...

📊 PHASE 8 — Payroll Entry + Salary Slip
  ✅ Payroll Entry: PAY-0001 — Arjun Kumar (22/26 days)
  ✅ Salary Slip: SLIP-0001
     Gross: ₹41,769.23 | Deduction: ₹6,650.77 | Net: ₹35,118.46
  ...

  ✅ All records inserted successfully with zero errors!
```

---

## 8. How to Use — Step by Step

### Create an Employee
1. Desk → Employee → New
2. Fill Employee Name (auto Title-Case)
3. Select Department → Designation
4. Set Joining Date (cannot be future)
5. Add Email + Phone (validated live)
6. Set Basic Salary
7. Status = Active
8. **Save** → Auto gets ID: `HR-0001`

### Mark Attendance
1. Desk → Attendance → New
2. Date defaults to **today** automatically
3. Select Employee → name auto-fills
4. Select Status: Present / Absent / Half Day
5. **Save** → Duplicate check runs automatically

### Apply for Leave (as Employee)
1. Desk → Leave Application → New
2. Employee auto-fills from logged-in user
3. Select Leave Type → balance shown
4. Set From Date and To Date
5. `total_days` **auto-calculates**
6. Add Reason
7. **Submit** → Status becomes Pending, HR notified by email

### Approve Leave (as HR Manager)
1. Open the Leave Application
2. Click **Action → Approve** or **Action → Reject**
3. Employee gets email notification

### Assign Salary Structure
1. Desk → Salary Structure → New
2. Select Employee → `basic_salary` **auto-fetches**
3. Adjust HRA%, DA%, PF%, Tax% if needed
4. **Live preview table** shows calculated amounts
5. **Save**

### Generate Payroll
1. Desk → Payroll Entry → New
2. Select Employee
3. Month defaults to current month, Year to current year
4. Click **Fetch Attendance** → present_days auto-fills
5. working_days auto-calculated, leave_days auto-calculated
6. **Live salary preview** shown
7. **Submit** → Salary Slip **auto-generated**

### View Salary Slip
1. Desk → Salary Slip
2. Find the slip (linked to Payroll Entry)
3. All values auto-calculated
4. Click **Print Salary Slip** for PDF

---

## 9. Server Script Logic

### Salary Calculation Formula

```
Per Day Salary  = basic_salary / working_days
Effective Basic = per_day_salary × present_days

HRA     = effective_basic × hra_percent / 100
DA      = effective_basic × da_percent  / 100
Gross   = effective_basic + HRA + DA

PF      = effective_basic × pf_percent  / 100
Tax     = gross            × tax_percent / 100

Net Salary = Gross − PF − Tax
```

### Example (Arjun Kumar)
```
Basic Salary   = ₹35,000
Working Days   = 26
Present Days   = 24

Per Day        = 35000 / 26 = ₹1,346.15
Effective Basic= 1346.15 × 24 = ₹32,307.69

HRA (20%)      = ₹6,461.54
DA  (10%)      = ₹3,230.77
Gross          = ₹42,000.00

PF  (12%)      = ₹3,876.92
Tax (5%)       = ₹2,100.00
Deduction      = ₹5,976.92

Net Salary     = ₹36,023.08
```

---

## 10. Role Permissions

| DocType | System Manager | HR Manager | Employee | Accountant |
|---------|---------------|------------|----------|------------|
| Department | Full | Full | Read | Read |
| Designation | Full | Full | Read | Read |
| Employee | Full | Full | Own only | Read |
| Attendance | Full | Full | Own + Create | Read |
| Leave Type | Full | Full | Read | — |
| Leave Application | Full | Full + Approve | Own + Create | — |
| Salary Structure | Full | Full | — | Read |
| Payroll Entry | Full | Full + Submit | — | Full + Submit |
| Salary Slip | Full | Full | Own only | Full |

### Set up via:
`Desk → Setup → Role Permissions Manager → Select DocType`

---

## 11. Troubleshooting

### DocTypes not showing after migrate
```bash
bench --site hr console
# Then:
frappe.db.sql("SELECT name FROM tabDocType WHERE module='Management'", as_dict=True)
exit()
```
If empty, re-run the JSON setup script.

### "Orphaned DocType" deleted on migrate
This happens when JSON files are missing. Ensure all `.json` files exist in:
```
apps/management/management/doctype/<name>/<name>.json
```

### Client script not running
1. Go to Desk → Client Script → find your script
2. Make sure **Enabled** checkbox is ticked
3. Hard refresh browser: `Ctrl + Shift + R`

### Salary Slip not generating on Payroll submit
Check that:
1. A Salary Structure exists for the employee
2. Payroll Entry has `working_days > 0` and `present_days >= 0`
3. Check bench error log: `bench --site hr error-log`

### Attendance fetch returning 0
Verify attendance records exist for the employee in that month:
```bash
bench --site hr console
frappe.db.sql("""
    SELECT date, status FROM tabAttendance
    WHERE employee='HR-0001' AND MONTH(date)=6 AND YEAR(date)=2025
""")
exit()
```

### Permission denied errors
Make sure roles are assigned to the user:
`Desk → User → [username] → Roles → Add HR Manager`

---

## File Structure

```
apps/management/management/
├── doctype/
│   ├── department/
│   │   ├── department.json
│   │   └── department.py
│   ├── designation/
│   │   ├── designation.json
│   │   └── designation.py
│   ├── employee/
│   │   ├── employee.json
│   │   └── employee.py
│   ├── attendance/
│   │   ├── attendance.json
│   │   └── attendance.py
│   ├── leave_type/
│   │   ├── leave_type.json
│   │   └── leave_type.py
│   ├── leave_application/
│   │   ├── leave_application.json
│   │   └── leave_application.py
│   ├── salary_structure/
│   │   ├── salary_structure.json
│   │   └── salary_structure.py
│   ├── payroll_entry/
│   │   ├── payroll_entry.json
│   │   └── payroll_entry.py
│   └── salary_slip/
│       ├── salary_slip.json
│       └── salary_slip.py
├── client_scripts/
│   └── all_client_scripts.js
└── sample_data/
    └── insert_sample_data.py
```

---

*Built with Frappe Framework v15 | Management App | 2025*
