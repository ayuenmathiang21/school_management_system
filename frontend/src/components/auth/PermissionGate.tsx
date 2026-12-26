import type { ReactNode } from "react";
import { useAuth } from "../../hooks/useAuth";

interface PermissionGateProps {
  permissions?: string[];
  roles?: string[];
  requireAllPermissions?: boolean;
  fallback?: ReactNode;
  children: ReactNode;
}

export default function PermissionGate({
  permissions = [],
  roles = [],
  requireAllPermissions = false,
  fallback = null,
  children,
}: PermissionGateProps) {
  const { hasAnyPermission, hasAllPermissions, hasAnyRole } = useAuth();
  const permissionsAllowed = !permissions.length || (requireAllPermissions
    ? hasAllPermissions(permissions)
    : hasAnyPermission(permissions));
  const rolesAllowed = !roles.length || hasAnyRole(roles);

  return permissionsAllowed && rolesAllowed ? <>{children}</> : <>{fallback}</>;
}
