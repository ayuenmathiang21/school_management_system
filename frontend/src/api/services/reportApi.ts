import { apiClient } from "../axios";
import { endpoints } from "../endpoints";
import type { QueryParams } from "../../types/api";

export const reportApi = {
  async systemAnalytics(params?: QueryParams) { return (await apiClient.get(endpoints.core.reports.systemAnalytics, { params })).data; },
  async userActivity(params?: QueryParams) { return (await apiClient.get(endpoints.core.reports.userActivity, { params })).data; },
  async loginReport(params?: QueryParams) { return (await apiClient.get(endpoints.core.reports.login, { params })).data; },
  async sessionReport(params?: QueryParams) { return (await apiClient.get(endpoints.core.reports.sessions, { params })).data; },
  async notificationReport(params?: QueryParams) { return (await apiClient.get(endpoints.core.reports.notifications, { params })).data; },
  async roleDistribution(params?: QueryParams) { return (await apiClient.get(endpoints.core.reports.roles, { params })).data; },
  async dailyLogins(params?: QueryParams) { return (await apiClient.get(endpoints.core.charts.dailyLogins, { params })).data; },
  async notificationsChart(params?: QueryParams) { return (await apiClient.get(endpoints.core.charts.notifications, { params })).data; },
  async auditActionsChart(params?: QueryParams) { return (await apiClient.get(endpoints.core.charts.auditActions, { params })).data; },
};
