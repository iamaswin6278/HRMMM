import { createRouter, createWebHistory } from 'vue-router'
import { useAuthStore } from '../store/auth'

// Layouts
import AdminLayout from '../layouts/AdminLayout.vue'
import EmployeeLayout from '../layouts/EmployeeLayout.vue'

const routes = [
  // ── Auth ──
  {
    path: '/login',
    name: 'Login',
    component: () => import('../views/auth/Login.vue'),
    meta: { public: true, hideForAuth: true, layout: 'blank' }
  },
  {
    path: '/change-password',
    name: 'ChangePassword',
    component: () => import('../views/auth/ChangePassword.vue'),
    meta: { layout: 'blank' }
  },

  // ── HR / Admin ──
  {
    path: '/',
    component: AdminLayout,
    meta: { roles: ['HR Manager', 'System Manager', 'Administrator'] },
    children: [
      { path: '',                  name: 'Dashboard',          component: () => import('../views/admin/Dashboard.vue') },
      { path: 'employees',         name: 'Employees',          component: () => import('../views/admin/Employees.vue') },
      { path: 'employees/:id',     name: 'EmployeeDetail',     component: () => import('../views/admin/EmployeeDetail.vue') },
      { path: 'attendance',        name: 'Attendance',         component: () => import('../views/admin/Attendance.vue') },
      { path: 'leave',             name: 'Leave',              component: () => import('../views/admin/Leave.vue') },
      { path: 'payroll',           name: 'Payroll',            component: () => import('../views/admin/Payroll.vue') },
      { path: 'salary-structures', name: 'SalaryStructures',   component: () => import('../views/admin/SalaryStructures.vue') },
      { path: 'departments',       name: 'Departments',        component: () => import('../views/admin/DepartmentsView.vue') },
      { path: 'designations',      name: 'Designations',       component: () => import('../views/admin/DesignationsView.vue') },
      { path: 'leave-types',       name: 'LeaveTypes',         component: () => import('../views/admin/LeaveTypesView.vue') },
      { path: 'settings',          name: 'Settings',           component: () => import('../views/admin/Settings.vue') }
    ]
  },

  // ── Employee Self-Service ──
  {
    path: '/me',
    component: EmployeeLayout,
    meta: { roles: ['Employee Self Service'] },
    children: [
      { path: '',           name: 'MyDashboard',  component: () => import('../views/employee/MyDashboard.vue') },
      { path: 'attendance', name: 'MyAttendance', component: () => import('../views/employee/MyAttendance.vue') },
      { path: 'leave',      name: 'MyLeave',      component: () => import('../views/employee/MyLeave.vue') },
      { path: 'payslips',   name: 'MyPayslips',   component: () => import('../views/employee/MyPayslips.vue') },
      { path: 'profile',    name: 'MyProfile',    component: () => import('../views/employee/MyProfile.vue') }
    ]
  },

  { path: '/:pathMatch(.*)*', redirect: '/login' }
]

const router = createRouter({
  history: createWebHistory('/hr_portal/'),
  routes
})

// ── Navigation guard ──
router.beforeEach(async (to) => {
  const auth = useAuthStore()

  if (!auth.initialized) {
    await auth.fetchUser()
  }

  if (to.meta.hideForAuth && auth.isLoggedIn) return auth.homeRoute

  if (to.meta.public) return true

  if (!auth.isLoggedIn) {
    return { path: '/login', query: { redirect: to.fullPath } }
  }

  // Force password change
  if (auth.mustChangePassword && to.path !== '/change-password') {
    return '/change-password'
  }
  if (!auth.mustChangePassword && to.path === '/change-password') {
    return auth.homeRoute
  }

  // Role check
  if (to.meta.roles?.length) {
    const allowed = to.meta.roles.some(r => auth.roles.includes(r))
    if (!allowed) return auth.homeRoute
  }

  return true
})

export default router