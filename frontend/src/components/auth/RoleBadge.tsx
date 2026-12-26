import { ROLE_LABELS } from "../../constants/authorization";
import type { RoleCode } from "../../constants/permissions";

export default function RoleBadge({ role }: { role: string }) {
  const label = ROLE_LABELS[role as RoleCode] ?? role.replace(/_/g, " ").toLowerCase().replace(/\b\w/g, c => c.toUpperCase());
  return <span className="role-badge">{label}</span>;
}
