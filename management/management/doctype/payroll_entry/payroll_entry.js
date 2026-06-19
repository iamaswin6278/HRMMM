frappe.ui.form.on('Payroll Entry', {

    onload(frm) {
        if (frm.is_new()) {
            // Auto-set current year
            frm.set_value('year', new Date().getFullYear());

            // Auto-set current month
            const months = ['January','February','March','April','May','June',
                           'July','August','September','October','November','December'];
            frm.set_value('month', months[new Date().getMonth()]);
        }
    },

    // Triggers after onload — sets working days and fetches attendance
    refresh(frm) {
        if (frm.is_new()) {
            // Small delay to ensure month/year are set first
            setTimeout(() => {
                if (frm.doc.month && frm.doc.year) {
                    set_working_days(frm);
                }
            }, 500);
        }

        // Add Fetch Attendance button
        if (!frm.is_new() && frm.doc.docstatus === 0) {
            frm.add_custom_button(__('Fetch Attendance'), () => {
                fetch_attendance(frm);
            });
        }
    },

    employee(frm) {
        if (frm.doc.employee) {
            frappe.db.get_value('Employee', frm.doc.employee, 'employee_name', (r) => {
                if (r) frm.set_value('employee_name', r.employee_name);
            });
            if (frm.doc.month && frm.doc.year) {
                fetch_attendance(frm);
            }
        }
    },

    month(frm) {
        set_working_days(frm);
        if (frm.doc.employee) fetch_attendance(frm);
    },

    year(frm) {
        set_working_days(frm);
        if (frm.doc.employee) fetch_attendance(frm);
    },

    present_days(frm) {
        let leave = (frm.doc.working_days || 0) - (frm.doc.present_days || 0);
        frm.set_value('leave_days', leave < 0 ? 0 : leave);
        show_preview(frm);
    },

    working_days(frm) {
        let leave = (frm.doc.working_days || 0) - (frm.doc.present_days || 0);
        frm.set_value('leave_days', leave < 0 ? 0 : leave);
        show_preview(frm);
    }
});


function set_working_days(frm) {
    if (!frm.doc.month || !frm.doc.year) return;

    const monthMap = {
        'January':1,'February':2,'March':3,'April':4,
        'May':5,'June':6,'July':7,'August':8,
        'September':9,'October':10,'November':11,'December':12
    };

    const m = monthMap[frm.doc.month];
    const y = parseInt(frm.doc.year);
    const totalDays = new Date(y, m, 0).getDate();

    let working = 0;
    for (let d = 1; d <= totalDays; d++) {
        if (new Date(y, m - 1, d).getDay() !== 0) {  // exclude Sundays
            working++;
        }
    }

    frm.set_value('working_days', working);
    frappe.show_alert({
        message: `Working days set to <b>${working}</b> for ${frm.doc.month} ${y}`,
        indicator: 'blue'
    });
}


function fetch_attendance(frm) {
    if (!frm.doc.employee || !frm.doc.month || !frm.doc.year) return;

    const monthMap = {
        'January':1,'February':2,'March':3,'April':4,
        'May':5,'June':6,'July':7,'August':8,
        'September':9,'October':10,'November':11,'December':12
    };

    const m = String(monthMap[frm.doc.month]).padStart(2, '0');
    const y = frm.doc.year;

    frappe.call({
        method: 'frappe.client.get_list',
        args: {
            doctype: 'Attendance',
            filters: [
                ['employee', '=', frm.doc.employee],
                ['date', 'like', `${y}-${m}-%`]
            ],
            fields: ['status', 'date'],
            limit_page_length: 100
        },
        callback(r) {
            if (r.message && r.message.length) {
                const present  = r.message.filter(a => a.status === 'Present').length;
                const halfDay  = r.message.filter(a => a.status === 'Half Day').length;
                const total    = present + (halfDay * 0.5);
                const leave    = (frm.doc.working_days || 0) - total;

                frm.set_value('present_days', total);
                frm.set_value('leave_days', leave < 0 ? 0 : leave);

                frappe.show_alert({
                    message: `Attendance fetched: <b>${present}</b> Present + <b>${halfDay}</b> Half Day = <b>${total}</b> days`,
                    indicator: 'green'
                });

                show_preview(frm);
            } else {
                frappe.show_alert({
                    message: `No attendance found for ${frm.doc.month} ${y}`,
                    indicator: 'orange'
                });
            }
        }
    });
}


function show_preview(frm) {
    if (!frm.doc.employee || !frm.doc.working_days) return;

    frappe.call({
        method: 'frappe.client.get_list',
        args: {
            doctype: 'Salary Structure',
            filters: { employee: frm.doc.employee },
            fields: ['basic_salary','hra_percent','da_percent','pf_percent','tax_percent'],
            limit_page_length: 1
        },
        callback(r) {
            if (r.message && r.message.length) {
                const ss      = r.message[0];
                const working = frm.doc.working_days || 1;
                const present = frm.doc.present_days || 0;
                const basic   = (ss.basic_salary / working) * present;
                const hra     = basic * (ss.hra_percent / 100);
                const da      = basic * (ss.da_percent  / 100);
                const gross   = basic + hra + da;
                const pf      = basic * (ss.pf_percent  / 100);
                const tax     = gross  * (ss.tax_percent / 100);
                const net     = gross - pf - tax;

                const fmt = n => '₹' + n.toLocaleString('en-IN', { minimumFractionDigits: 2, maximumFractionDigits: 2 });

                frm.set_intro(
                    `<b>Salary Preview</b> — ${present}/${working} days &nbsp;|&nbsp; ` +
                    `Gross: <b>${fmt(gross)}</b> &nbsp;|&nbsp; ` +
                    `Deduction: <b>${fmt(pf + tax)}</b> &nbsp;|&nbsp; ` +
                    `<span style="color:green;font-weight:bold">Net: ${fmt(net)}</span>`,
                    'blue'
                );
            }
        }
    });
}
