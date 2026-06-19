import { call } from './index'

export const login = (usr, pwd) =>
  call('management.api.login', { usr, pwd })

export const logout = () =>
  call('management.api.logout')

export const getCurrentUser = () =>
  call('management.api.get_current_user', {}, { readOnly: true })

export const changePassword = (old_password, new_password) =>
  call('management.api.change_password', { old_password, new_password })