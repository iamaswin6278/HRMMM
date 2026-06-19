// ============================================================
// 1. EMPLOYEE — Auto-fill + Validations
// ============================================================
// DocType: Employee | Script Type: Form
 
frappe.ui.form.on('Employee', {
 
    refresh(frm) {
        // Show inactive banner
        if (frm.doc.status === 'Inactive') {
            frm.dashboard.set_headline_alert(
                '<span class="text-danger font-weight-bold">⚠ This Employee is Inactive</span>'
            );
        }
 
        // Show joining info
        if (!frm.is_new() && frm.doc.joining_date) {
            let days = frappe.datetime.get_day_diff(
                frappe.datetime.nowdate(), frm.doc.joining_date
            );
            frm.set_intro(
                `Employee since <b>${frm.doc.joining_date}</b> — ${days} days`, 'blue'
            );
        }
    },
 
    // Auto-uppercase employee name
    employee_name(frm) {
        if (frm.doc.employee_name) {
            frm.set_value(
                'employee_name',
                frm.doc.employee_name.replace(/\b\w/g, c => c.toUpperCase())
            );
        }
    },
 
    // Validate email format live
    email(frm) {
        if (frm.doc.email && !frm.doc.email.includes('@')) {
            frappe.show_alert({ message: 'Enter a valid email address', indicator: 'red' });
        }
    },
 
    // Validate phone live
    phone(frm) {
        if (frm.doc.phone) {
            let clean = frm.doc.phone.replace(/[+\-\s]/g, '');
            if (!/^\d+$/.test(clean)) {
                frappe.show_alert({ message: 'Phone must contain only digits', indicator: 'orange' });
            }
        }
    },
 
    // Warn on negative salary
    basic_salary(frm) {
        if (frm.doc.basic_salary < 0) {
            frappe.show_alert({ message: 'Basic Salary cannot be negative', indicator: 'red' });
            frm.set_value('basic_salary', 0);
        }
    }
});
