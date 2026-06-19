 
// ============================================================
// 6. SALARY SLIP — Auto-calculate on any change
// ============================================================
// DocType: Salary Slip | Script Type: Form
 
frappe.ui.form.on('Salary Slip', {
 
    basic_salary(frm) { recalculate_slip(frm); },
    hra(frm)          { recalculate_slip(frm); },
    da(frm)           { recalculate_slip(frm); },
    pf(frm)           { recalculate_slip(frm); },
    tax(frm)          { recalculate_slip(frm); },
 
    refresh(frm) {
        recalculate_slip(frm);
 
        // Print button for salary slip
        if (!frm.is_new()) {
            frm.add_custom_button(__('Print Salary Slip'), () => {
                frappe.set_route('print', 'Salary Slip', frm.doc.name);
            });
        }
    }
});
 
function recalculate_slip(frm) {
    let basic = frm.doc.basic_salary || 0;
    let hra   = frm.doc.hra   || 0;
    let da    = frm.doc.da    || 0;
    let pf    = frm.doc.pf    || 0;
    let tax   = frm.doc.tax   || 0;
 
    let gross     = basic + hra + da;
    let deduction = pf + tax;
    let net       = gross - deduction;
 
    frm.set_value('gross_salary', parseFloat(gross.toFixed(2)));
    frm.set_value('deduction',    parseFloat(deduction.toFixed(2)));
    frm.set_value('net_salary',   parseFloat(net.toFixed(2)));
 
    let fmt = (n) => '₹' + n.toLocaleString('en-IN', { minimumFractionDigits: 2 });
    frm.set_intro(
        `Gross: <b>${fmt(gross)}</b> | Deduction: <b style="color:red">${fmt(deduction)}</b> | Net Salary: <b style="color:green">${fmt(net)}</b>`,
        'green'
    );
}
 
