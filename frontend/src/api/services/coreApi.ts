import { apiClient } from "../axios";
import { createCrudService, getBlob } from "../crud";
import { actionPath, endpoints } from "../endpoints";
import type { QueryParams } from "../../types/api";

export const userApi = createCrudService(endpoints.core.users);
export const roleApi = createCrudService(endpoints.core.roles);
export const permissionApi = createCrudService(endpoints.core.permissions);
export const userRoleApi = createCrudService(endpoints.core.userRoles);
export const rolePermissionApi = createCrudService(endpoints.core.rolePermissions);
export const notificationApi = createCrudService(endpoints.core.notifications);
export const auditLogApi = createCrudService(endpoints.core.auditLogs);
export const loginAttemptApi = createCrudService(endpoints.core.loginAttempts);
export const userSessionApi = createCrudService(endpoints.core.userSessions);
export const systemSettingApi = createCrudService(endpoints.core.systemSettings);

export const dashboardApi = {
  async dashboard() { return (await apiClient.get(endpoints.core.dashboard)).data; },
  async overview() { return (await apiClient.get(endpoints.core.dashboardOverview)).data; },
  async summary() { return (await apiClient.get(endpoints.core.dashboardSummary)).data; },
  async recentActivity() { return (await apiClient.get(endpoints.core.recentActivity)).data; },
  async systemHealth() { return (await apiClient.get(endpoints.core.systemHealth)).data; },
};

export const coreActionsApi = {
  async lockUser(id: number | string) { return (await apiClient.post(actionPath(endpoints.core.users, id, "lock"))).data; },
  async unlockUser(id: number | string) { return (await apiClient.post(actionPath(endpoints.core.users, id, "unlock"))).data; },
  async resetUserPassword(id: number | string) { return (await apiClient.post(actionPath(endpoints.core.users, id, "reset_password"))).data; },
  async markNotificationRead(id: number | string) { return (await apiClient.post(actionPath(endpoints.core.notifications, id, "mark_read"))).data; },
  async markNotificationUnread(id: number | string) { return (await apiClient.post(actionPath(endpoints.core.notifications, id, "mark_unread"))).data; },
  async markAllNotificationsRead() { return (await apiClient.post(`${endpoints.core.notifications}mark_all_read/`)).data; },
  async terminateSession(id: number | string) { return (await apiClient.post(actionPath(endpoints.core.userSessions, id, "terminate"))).data; },
  async activeSystemSettings(params?: QueryParams) { return (await apiClient.get(`${endpoints.core.systemSettings}active/`, { params })).data; },
};

export const systemApi = {
  async schoolInformation() { return (await apiClient.get(endpoints.core.schoolInformation)).data; },
  async emailConfiguration() { return (await apiClient.get(endpoints.core.emailConfiguration)).data; },
  async smsConfiguration() { return (await apiClient.get(endpoints.core.smsConfiguration)).data; },
  async securityConfiguration() { return (await apiClient.get(endpoints.core.securityConfiguration)).data; },
  async backupConfiguration() { return (await apiClient.get(endpoints.core.backupConfiguration)).data; },
  async systemAdministration() { return (await apiClient.get(endpoints.core.systemAdmin)).data; },
  async maintenance() { return (await apiClient.get(endpoints.core.maintenance)).data; },
  async backup() { return (await apiClient.post(endpoints.core.backup)).data; },
  async restore(payload: FormData) { return (await apiClient.post(endpoints.core.restore, payload)).data; },
  async diagnostics() { return (await apiClient.get(endpoints.core.diagnostics)).data; },
  async reset() { return (await apiClient.post(endpoints.core.reset)).data; },
  async exportUsers(params?: QueryParams) { return getBlob(endpoints.core.exports.users, params); },
  async exportAuditLogs(params?: QueryParams) { return getBlob(endpoints.core.exports.auditLogs, params); },
};
