import {
  useCallback,
  useEffect,
  useMemo,
  useState,
  type ReactNode,
} from "react";

import { authApi } from "../api/authApi";
import {
  clearTokens,
  getAccessToken,
  getRefreshToken,
  refreshAccessToken,
  setTokens,
} from "../api/axios";

import { AuthContext } from "./AuthContext";

import type { AuthUser } from "../types/auth";

// ============================================================
// Helpers
// ============================================================

function normalizeUser(
  user: Partial<AuthUser>,
): AuthUser {
  return {
    id: Number(user.id),
    username: user.username ?? "",
    email: user.email,
    first_name: user.first_name,
    last_name: user.last_name,
    is_active: user.is_active,
    email_verified: user.email_verified,
    is_staff: user.is_staff,
    is_superuser: user.is_superuser,
    roles: Array.isArray(user.roles)
      ? user.roles
      : [],
    permissions: Array.isArray(user.permissions)
      ? user.permissions
      : [],
  };
}

// ============================================================
// Provider
// ============================================================

export function AuthProvider({
  children,
}: {
  children: ReactNode;
}) {
  const [user, setUser] =
    useState<AuthUser | null>(null);

  const [isInitializing, setIsInitializing] =
    useState(true);

  // ==========================================================
  // Refresh Current User
  // ==========================================================

  const refreshUser = useCallback(
    async () => {
      try {
        /*
         * If there is no access token but a refresh token
         * exists, obtain a new access token first.
         */
        if (
          !getAccessToken() &&
          getRefreshToken()
        ) {
          await refreshAccessToken();
        }

        /*
         * No usable access token means the user
         * is not authenticated.
         */
        if (!getAccessToken()) {
          setUser(null);
          return;
        }

        /*
         * Load the authenticated user's profile.
         */
        const profile =
          await authApi.profile();

        setUser(
          normalizeUser(profile),
        );
      } catch {
        clearTokens();
        setUser(null);
      }
    },
    [],
  );

  // ==========================================================
  // Initial Authentication Check
  // ==========================================================

  useEffect(() => {
    let active = true;

    const initializeAuth = async () => {
      try {
        await refreshUser();
      } finally {
        if (active) {
          setIsInitializing(false);
        }
      }
    };

    void initializeAuth();

    // --------------------------------------------------------
    // Authentication expiration event
    // --------------------------------------------------------

    const onExpired = () => {
      clearTokens();
      setUser(null);
    };

    window.addEventListener(
      "auth:expired",
      onExpired,
    );

    // --------------------------------------------------------
    // Cleanup
    // --------------------------------------------------------

    return () => {
      active = false;

      window.removeEventListener(
        "auth:expired",
        onExpired,
      );
    };
  }, [refreshUser]);

  // ==========================================================
  // Login
  // ==========================================================

  const login = useCallback(
    async (
      username: string,
      password: string,
    ) => {
      const response =
        await authApi.login({
          username,
          password,
        });

      setTokens(
        response.access,
        response.refresh,
      );

      setUser(
        normalizeUser(
          response.user,
        ),
      );
    },
    [],
  );

  // ==========================================================
  // Logout
  // ==========================================================

  const logout = useCallback(
    async () => {
      const refresh =
        getRefreshToken();

      try {
        if (refresh) {
          await authApi.logout(
            refresh,
          );
        }
      } finally {
        clearTokens();
        setUser(null);
      }
    },
    [],
  );

  // ==========================================================
  // Context Value
  // ==========================================================

  const value = useMemo(
    () => ({
      user,

      isAuthenticated:
        Boolean(user),

      isInitializing,

      login,

      logout,

      refreshUser,

      hasRole: (
        role: string,
      ) =>
        Boolean(
          user?.roles.includes(
            role,
          ),
        ),

      hasPermission: (
        permission: string,
      ) =>
        Boolean(
          user?.permissions.includes(
            permission,
          ) ||
            user?.is_superuser,
        ),

      isAdmin:
        Boolean(
          user?.is_staff ||
            user?.is_superuser,
        ),

      hasAnyRole: (
        roles: string[],
      ) =>
        roles.some(
          (role) =>
            Boolean(
              user?.roles.includes(
                role,
              ),
            ),
        ),

      hasAnyPermission: (
        permissions: string[],
      ) =>
        Boolean(
          user?.is_superuser,
        ) ||
        permissions.some(
          (permission) =>
            Boolean(
              user?.permissions.includes(
                permission,
              ),
            ),
        ),

      hasAllPermissions: (
        permissions: string[],
      ) =>
        Boolean(
          user?.is_superuser,
        ) ||
        permissions.every(
          (permission) =>
            Boolean(
              user?.permissions.includes(
                permission,
              ),
            ),
        ),
    }),
    [
      user,
      isInitializing,
      login,
      logout,
      refreshUser,
    ],
  );

  // ==========================================================
  // Render
  // ==========================================================

  return (
    <AuthContext.Provider
      value={value}
    >
      {children}
    </AuthContext.Provider>
  );
}