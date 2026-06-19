// ============================================================
// 3. LEAVE APPLICATION — Auto-calc days + Balance check
// ============================================================
// DocType: Leave Application | Script Type: Form
 
frappe.ui.form.on('Leave Application', {
 
    onload(frm) {
        // Default employee to logged-in user's linked employee
        if (frm.is_new()) {
            frappe.call({
                method: 'frappe.client.get_list',
                args: {
                    doctype: 'Employee',
                    filters: { user_id: frappe.session.user },
                    fields: ['name', 'employee_name']
                },
                callback(r) {
                    if (r.message && r.message.length) {
                        frm.set_value('employee', r.message[0].name);
                    }
                }
            });
        }
    },
 
    refresh(frm) {
        // Show Approve/Reject buttons for HR Manager on Pending applications
        if (
            frm.doc.status === 'Pending' &&
            frappe.user.has_role('HR Manager') &&
            frm.doc.docstatus === 1 &&
            !frm.is_new()
        ) {
            frm.add_custom_button(__('Approve'), () => update_leave_status(frm, 'Approved'), __('Action'));
            frm.add_custom_button(__('Reject'),  () => update_leave_status(frm, 'Rejected'),  __('Action'));
        }
 
        // Color status
        let colors = {
            'Draft': 'grey', 'Pending': 'orange',
            'Approved': 'green', 'Rejected': 'red'
        };
        if (frm.doc.status) {
            frm.set_intro(`Status: <b>${frm.doc.status}</b>`, colors[frm.doc.status]);
        }
    },
 
    // Auto-fill employee name when employee is selected
    employee(frm) {
        if (frm.doc.employee) {
            frappe.db.get_value('Employee', frm.doc.employee, 'employee_name', (r) => {
                if (r) frm.set_value('employee_name', r.employee_name);
            });
        }
    },
 
    // Calculate total days when from_date changes
    from_date(frm) {
        calculate_leave_days(frm);
    },
 
    // Calculate total days when to_date changes
    to_date(frm) {
        calculate_leave_days(frm);
    },
 
    // Show remaining balance when leave type selected
    leave_type(frm) {
        if (frm.doc.leave_type && frm.doc.employee) {
            show_leave_balance(frm);
        }
    }
});
 
function calculate_leave_days(frm) {
    if (frm.doc.from_date && frm.doc.to_date) {
        if (frappe.datetime.get_day_diff(frm.doc.to_date, frm.doc.from_date) < 0) {
            frappe.show_alert({ message: 'To Date must be after From Date', indicator: 'red' });
            frm.set_value('to_date', '');
            frm.set_value('total_days', 0);
            return;
        }
        let days = frappe.datetime.get_day_diff(frm.doc.to_date, frm.doc.from_date) + 1;
        frm.set_value('total_days', days);
        frappe.show_alert({ message: `Total Leave Days: <b>${days}</b>`, indicator: 'blue' });
    }
}
 
function show_leave_balance(frm) {
    frappe.call({
        method: 'frappe.client.get_value',
        args: { doctype: 'Leave Type', name: frm.doc.leave_type, fieldname: 'allowed_days' },
        callback(r) {
            if (r.message) {
                let allowed = r.message.allowed_days;
                // Get used leaves
                frappe.db.sql = undefined; // client can't SQL — show allowed only
                frm.set_intro(
                    `Leave Type: <b>${frm.doc.leave_type}</b> | Allowed: <b>${allowed} days/year</b>`,
                    'blue'
                );
            }
        }
    });
}
 
function update_leave_status(frm, status) {
    frappe.confirm(
        `Are you sure you want to <b>${status}</b> this leave application?`,
        () => {
            frappe.call({
                method: 'management.management.doctype.leave_application.leave_application.approve_or_reject',
                args: { doc_name: frm.doc.name, action: status },
                callback(r) {
                    frm.reload_doc();
                    frappe.show_alert({
                        message: `Leave <b>${status}</b> successfully`,
                        indicator: status === 'Approved' ? 'green' : 'red'
                    });
                }
            });
        }
    );
}
