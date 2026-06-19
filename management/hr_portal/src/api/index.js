import axios from 'axios'

// ─── Axios instance pointing to Frappe backend ───────────────────────────────
const api = axios.create({
  baseURL: '/',
  withCredentials: true,
  headers: { 'Content-Type': 'application/json', 'X-Requested-With': 'XMLHttpRequest' }
})

// Inject Frappe CSRF token on every mutating request
api.interceptors.request.use(config => {
  if (['post','put','patch','delete'].includes(config.method)) {
    config.headers['X-Frappe-CSRF-Token'] =
      window.frappe?.csrf_token || window.__FRAPPE__?.csrf_token || getCookie('csrf_token') || ''
  }
  return config
})

// Unwrap Frappe's { message: ... } envelope
api.interceptors.response.use(
  res  => res.data?.message !== undefined ? { ...res, data: res.data.message } : res,
  err  => {
    // 🔒 Session expired or unauthorized → auto-logout
    if (err.response?.status === 401 || err.response?.status === 403) {
      if (!window.location.pathname.includes('/login')) {
        import('../store/auth').then(({ useAuthStore }) => {
          const auth = useAuthStore()
          auth.reset()
          window.location.href = '/hr_portal/login'
        })
      }
    }

    const msg = err.response?.data?._server_messages
      ? JSON.parse(JSON.parse(err.response.data._server_messages)[0]).message
      : err.response?.data?.exception || err.message
    return Promise.reject(new Error(msg))
  }
)

function getCookie(name) {
  const match = document.cookie.match(new RegExp('(^| )' + name + '=([^;]+)'))
  return match ? match[2] : ''
}

function buildQuery(args = {}) {
  const params = new URLSearchParams()
  Object.entries(args).forEach(([key, value]) => {
    if (value !== undefined && value !== null && value !== '') {
      params.set(key, value)
    }
  })
  return params.toString()
}

// ─── Frappe method caller ────────────────────────────────────────────────────
const call = (method, args = {}, opts = {}) => {
  const isReadOnly = opts.readOnly ?? false
  const url = `/api/method/${method}`

  if (isReadOnly) {
    const qs = buildQuery(args)
    return api.get(qs ? `${url}?${qs}` : url).then(r => r.data)
  }

  return api.post(url, args).then(r => r.data)
}

// ─── API methods ─────────────────────────────────────────────────────────────

// Dashboard
export const getDashboardStats = () =>
  call('management.api.get_dashboard_stats', {}, { readOnly: true })

// Employees
export const getEmployees = (params = {}) =>
  call('management.api.get_employees', params, { readOnly: true })

export const getEmployee = (id) =>
  call('management.api.get_employee', { employee_id: id }, { readOnly: true })

export const createEmployee = (data) =>
  call('management.api.create_employee', { data: JSON.stringify(data) })

export const updateEmployee = (id, data) =>
  call('management.api.update_employee', { employee_id: id, data: JSON.stringify(data) })

export const deleteEmployee = (id) =>
  call('management.api.delete_employee', { employee_id: id })

// Attendance
export const getAttendance = (params = {}) =>
  call('management.api.get_attendance', params, { readOnly: true })

export const markAttendance = (employee, date, status) =>
  call('management.api.mark_attendance', { employee, date, status })

// Leave
export const getLeaveApplications = (params = {}) =>
  call('management.api.get_leave_applications', params, { readOnly: true })

export const applyLeave = (data) =>
  call('management.api.apply_leave', data)

export const updateLeaveStatus = (doc_name, action) =>
  call('management.api.update_leave_status', { doc_name, action })

// Payroll
export const getSalarySlips = (params = {}) =>
  call('management.api.get_salary_slips', params, { readOnly: true })

export const runPayroll = (data) =>
  call('management.api.run_payroll', data)

// Salary Structure
export const getSalaryStructures = (params = {}) =>
  call('management.api.get_salary_structures', params, { readOnly: true })

export const createSalaryStructure = (data) =>
  call('management.api.create_salary_structure', { data: JSON.stringify(data) })

export const updateSalaryStructure = (id, data) =>
  call('management.api.update_salary_structure', { structure_id: id, data: JSON.stringify(data) })

export const deleteSalaryStructure = (id) =>
  call('management.api.delete_salary_structure', { structure_id: id })

// Helpers
export const getDepartments  = () => call('management.api.get_departments', {}, { readOnly: true })
export const getDesignations = () => call('management.api.get_designations', {}, { readOnly: true })
export const getLeaveTypes   = () => call('management.api.get_leave_types', {}, { readOnly: true })
export const getActiveEmployees = () => call('management.api.get_active_employees', {}, { readOnly: true })

// Department CRUD
export const createDepartment = (name) =>
  call('management.api.create_department', { name })

export const deleteDepartment = (name) =>
  call('management.api.delete_department', { name })

// Designation CRUD
export const createDesignation = (name) =>
  call('management.api.create_designation', { name })

export const deleteDesignation = (name) =>
  call('management.api.delete_designation', { name })

// Leave Type CRUD
export const createLeaveType = (leave_name, allowed_days) =>
  call('management.api.create_leave_type', { leave_name, allowed_days })

export const updateLeaveType = (leave_name, allowed_days) =>
  call('management.api.update_leave_type', { leave_name, allowed_days })

export const deleteLeaveType = (leave_name) =>
  call('management.api.delete_leave_type', { leave_name })

// Employee self-service
export const getMySummary = () =>
  call('management.api.get_my_summary', {}, { readOnly: true })

// User management (HR only)
export const listPortalUsers = (params = {}) =>
  call('management.api.list_portal_users', params, { readOnly: true })

export const updateUserRoles = (user, roles) =>
  call('management.api.update_user_roles', { user, roles: JSON.stringify(roles) })

export const toggleUserStatus = (user, enabled) =>
  call('management.api.toggle_user_status', { user, enabled })

export const resetUserPassword = (user) =>
  call('management.api.reset_user_password', { user })

export { call }

export default api