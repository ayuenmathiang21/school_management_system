import { useEffect, useState } from "react";
import { Link, useNavigate, useParams } from "react-router-dom";
import { studentApi } from "../../api/studentApi";
import { normalizeApiError } from "../../api/error";
import StudentForm from "../../components/students/StudentForm";
import type { StudentDetail } from "../../types/student";

export default function StudentEditPage() {
  const { studentId } = useParams();
  const navigate = useNavigate();
  const [student, setStudent] = useState<StudentDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  useEffect(() => {
    if (!studentId) return;
    let cancelled = false;
    void studentApi.get(studentId).then((data) => { if (!cancelled) setStudent(data); }).catch((err) => { if (!cancelled) setError(normalizeApiError(err).message); }).finally(() => { if (!cancelled) setLoading(false); });
    return () => { cancelled = true; };
  }, [studentId]);

  if (!studentId) return <div className="alert alert-error">Student ID is missing.</div>;
  if (loading) return <div className="loading-container">Loading student…</div>;
  if (error) return <div className="alert alert-error">{error}</div>;
  if (!student) return <div className="empty-state">Student not found.</div>;

  return <section className="student-detail-page"><div className="page-header"><div><h1>Edit Student</h1><p>Update the student's master record.</p></div><Link className="btn btn-secondary" to={`/students/${student.student_id}`}>Cancel</Link></div>{error && <div className="alert alert-error">{error}</div>}<StudentForm initialStudent={student} loading={false} onCancel={() => navigate(`/students/${student.student_id}`)} onSubmit={async (data) => { await studentApi.update(student.student_id, data); navigate(`/students/${student.student_id}`); }} /></section>;
}
