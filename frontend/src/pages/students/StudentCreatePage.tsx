
import { useState } from "react";
import { Link, useNavigate } from "react-router-dom";

import { studentApi } from "../../api/studentApi";
import StudentForm from "../../components/students/StudentForm";

export default function StudentCreatePage() {
  const navigate = useNavigate();
  const [loading, setLoading] = useState(false);

  async function handleCreate(data: FormData) {
    setLoading(true);

    try {
      const student = await studentApi.create(data);
      navigate(`/students/${student.student_id}`);
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="student-detail-page">
      <div className="page-header">
        <div>
          <h1>Register New Student</h1>
          <p>Enter the student's personal and admission information.</p>
        </div>

        <Link className="btn btn-secondary" to="/students">
          Back to Students
        </Link>
      </div>

      <StudentForm
        loading={loading}
        onSubmit={handleCreate}
        onCancel={() => navigate("/students")}
      />
    </section>
  );
}
