export interface LoginRequest {
  username: string;
  password: string;
}

export interface AuthUser {
  id: number;
  username: string;
  email?: string;
  first_name?: string;
  last_name?: string;
  is_active?: boolean;
  is_staff?: boolean;
  is_superuser?: boolean;
  email_verified?: boolean;
  roles: string[];
  permissions: string[];
}

export interface LoginResponse {
  message?: string;
  access: string;
  refresh: string;
  user: AuthUser;
  session_id?: string;
}

export interface RefreshResponse {
  access: string;
  refresh?: string;
}
