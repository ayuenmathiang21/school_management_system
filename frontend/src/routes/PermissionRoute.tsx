import { Navigate, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../hooks/useAuth";
import LoadingState from "../components/common/LoadingState";

interface PermissionRouteProps {
  permissions?: string[];
  roles?: string[];
  adminOnly?: boolean;
  requireAllPermissions?: boolean;
}

export default function PermissionRoute({
  permissions = [],
  roles = [],
  adminOnly = false,
  requireAllPermissions = false,
}: PermissionRouteProps) {
  const { user, isInitializing, hasAnyPermission, hasAllPermissions, hasAnyRole, isAdmin } = useAuth();
  const location = useLocation();

  if (isInitializing) return <LoadingState message="Checking your access…" />;
  if (!user) return <Navigate to="/login" replace state={{ from: location.pathname }} />;
  if (adminOnly && !isAdmin) return <Navigate to="/forbidden" replace state={{ from: location.pathname }} />;

  const permissionAllowed = !permissions.length || (requireAllPermissions
    ? hasAllPermissions(permissions)
    : hasAnyPermission(permissions));
  if (!permissionAllowed) return <Navigate to="/forbidden" replace state={{ from: location.pathname }} />;

  if (roles.length && !hasAnyRole(roles)) return <Navigate to="/forbidden" replace state={{ from: location.pathname }} />;
  return <Outlet />;
}
