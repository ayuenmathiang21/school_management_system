import { useAuth } from "./useAuth";
import type { PermissionCode, RoleCode } from "../constants/permissions";

export function useAuthorization() {
  const auth = useAuth();
  return {
    ...auth,
    can: (permission: PermissionCode) => auth.hasPermission(permission),
    canAny: (permissions: PermissionCode[]) => auth.hasAnyPermission(permissions),
    canAll: (permissions: PermissionCode[]) => auth.hasAllPermissions(permissions),
    inRole: (role: RoleCode) => auth.hasRole(role),
    inAnyRole: (roles: RoleCode[]) => auth.hasAnyRole(roles),
  };
}
