import type { StudentStatus } from "../../types/student";

interface StudentStatusBadgeProps {
  status: StudentStatus;
}

const statusClasses: Record<StudentStatus, string> = {
  Registered: "status-registered",
  Active: "status-active",
  Suspended: "status-suspended",
  Transferred: "status-transferred",
  Withdrawn: "status-withdrawn",
  Graduated: "status-graduated",
  Alumni: "status-alumni",
};

function StudentStatusBadge({
  status,
}: StudentStatusBadgeProps) {
  return (
    <span
      className={`status-badge ${
        statusClasses[status]
      }`}
    >
      {status}
    </span>
  );
}

export default StudentStatusBadge;