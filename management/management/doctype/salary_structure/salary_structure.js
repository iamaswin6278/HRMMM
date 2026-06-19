 
// ============================================================
// 4. SALARY STRUCTURE — Auto-fetch salary + Live preview
// ============================================================
// DocType: Salary Structure | Script Type: Form
 
frappe.ui.form.on('Salary Structure', {
 
    // When employee selected — auto-fetch basic salary
    employee(frm) {
        if (frm.doc.employee) {
            frappe.db.get_value(
                'Employee', frm.doc.employee,
                ['employee_name', 'basic_salary', 'department', 'designation'],
                (r) => {
                    if (r) {
                        frm.set_value('employee_name', r.employee_name);
                        frm.set_value('basic_salary', r.basic_salary);
                        frappe.show_alert({
                            message: `Basic salary auto-filled from Employee: ₹${r.basic_salary}`,
                            indicator: 'green'
                        });
                        calculate_salary_preview(frm);
                    }
                }
            );
        }
    },
 
    basic_salary(frm)  { calculate_salary_preview(frm); },
    hra_percent(frm)   { calculate_salary_preview(frm); },
    da_percent(frm)    { calculate_salary_preview(frm); },
    pf_percent(frm)    { calculate_salary_preview(frm); },
    tax_percent(frm)   { calculate_salary_preview(frm); },
 
    refresh(frm) {
        calculate_salary_preview(frm);
    }
});
 
function calculate_salary_preview(frm) {
    let basic = frm.doc.basic_salary || 0;
    let hra   = basic * ((frm.doc.hra_percent  || 0) / 100);
    let da    = basic * ((frm.doc.da_percent   || 0) / 100);
    let gross = basic + hra + da;
    let pf    = basic * ((frm.doc.pf_percent   || 0) / 100);
    let tax   = gross * ((frm.doc.tax_percent  || 0) / 100);
    let net   = gross - pf - tax;
 
    let fmt = (n) => '₹' + n.toLocaleString('en-IN', { minimumFractionDigits: 2 });
 
    frm.set_intro(
        `<table style="width:100%;font-size:13px;border-collapse:collapse">
          <tr style="background:#f0f4f8">
            <th style="padding:6px;text-align:left">Component</th>
            <th style="padding:6px;text-align:right">Amount</th>
          </tr>
          <tr><td style="padding:5px">Basic</td><td style="text-align:right">${fmt(basic)}</td></tr>
          <tr><td style="padding:5px">HRA (${frm.doc.hra_percent || 0}%)</td><td style="text-align:right">${fmt(hra)}</td></tr>
          <tr><td style="padding:5px">DA (${frm.doc.da_percent  || 0}%)</td><td style="text-align:right">${fmt(da)}</td></tr>
          <tr style="background:#e8f5e9;font-weight:bold">
            <td style="padding:5px">Gross Salary</td><td style="text-align:right">${fmt(gross)}</td>
          </tr>
          <tr><td style="padding:5px;color:red">PF (${frm.doc.pf_percent  || 0}%)</td><td style="text-align:right;color:red">- ${fmt(pf)}</td></tr>
          <tr><td style="padding:5px;color:red">Tax (${frm.doc.tax_percent || 0}%)</td><td style="text-align:right;color:red">- ${fmt(tax)}</td></tr>
          <tr style="background:#fff3e0;font-weight:bold;font-size:14px">
            <td style="padding:6px">Net Salary</td><td style="text-align:right">${fmt(net)}</td>
          </tr>
        </table>`,
        'blue'
    );
}
 
