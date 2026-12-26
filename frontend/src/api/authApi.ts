import { apiClient } from "./axios";
import { endpoints } from "./endpoints";
import type { AuthUser, LoginRequest, LoginResponse } from "../types/auth";

export interface PreferencesResponse { [key: string]: unknown; }

export const authApi = {
  async login(data: LoginRequest) { return (await apiClient.post<LoginResponse>(endpoints.auth.login, data)).data; },
  async logout(refresh?: string) { return (await apiClient.post(endpoints.auth.logout, refresh ? { refresh } : {})).data; },
  async profile() { return (await apiClient.get<AuthUser>(endpoints.auth.profile)).data; },
  async updateProfile(data: { first_name?: string; last_name?: string; email?: string }) { return (await apiClient.put<AuthUser>(endpoints.auth.profile, data)).data; },
  async changePassword(data: { current_password: string; new_password: string }) { return (await apiClient.post(endpoints.auth.changePassword, data)).data; },
  async preferences() { return (await apiClient.get<PreferencesResponse>(endpoints.auth.preferences)).data; },
  async requestPasswordReset(email: string) { return (await apiClient.post(endpoints.auth.passwordResetRequest, { email })).data; },
  async confirmPasswordReset(data: { uid: string; token: string; new_password: string }) { return (await apiClient.post(endpoints.auth.passwordResetConfirm, data)).data; },
  async requestEmailVerification() { return (await apiClient.post(endpoints.auth.emailVerificationRequest)).data; },
  async confirmEmailVerification(data: { uid: string; token: string }) { return (await apiClient.post(endpoints.auth.emailVerificationConfirm, data)).data; },
};
