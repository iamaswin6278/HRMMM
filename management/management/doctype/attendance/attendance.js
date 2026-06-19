// ============================================================
// 2. ATTENDANCE — Auto-fill Employee Name + Date default
// ============================================================
// DocType: Attendance | Script Type: Form
 
frappe.ui.form.on('Attendance', {
 
    onload(frm) {
        // Default date to today for new records
        if (frm.is_new() && !frm.doc.date) {
            frm.set_value('date', frappe.datetime.nowdate());
        }
    },
 
    refresh(frm) {
        // Color-code status indicator
        if (!frm.is_new()) {
            let colors = { 'Present': 'green', 'Absent': 'red', 'Half Day': 'orange' };
            let color = colors[frm.doc.status] || 'grey';
            frm.set_intro(
                `Status: <b style="color:${color}">${frm.doc.status}</b>`, color
            );
        }
    },
 
    // When employee is selected — auto-fetch name and warn if inactive
    employee(frm) {
        if (frm.doc.employee) {
            frappe.db.get_value('Employee', frm.doc.employee, ['employee_name', 'status', 'department'], (r) => {
                if (r) {
                    frm.set_value('employee_name', r.employee_name);
                    if (r.status === 'Inactive') {
                        frappe.msgprint({
                            title: 'Inactive Employee',
                            message: `<b>${r.employee_name}</b> is currently Inactive. Attendance cannot be marked.`,
                            indicator: 'red'
                        });
                        frm.set_value('employee', '');
                        frm.set_value('employee_name', '');
                    }
                }
            });
        }
    }
});
