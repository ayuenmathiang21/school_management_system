import { useState } from "react";
import type { FormEvent } from "react";

import {
  Link,
  useNavigate,
} from "react-router-dom";

import { studentApi } from "../../api/studentApi";

import { normalizeApiError } from "../../api/error";

import type { StudentFormData } from "../../types/student";

function StudentCreatePage() {
  const navigate = useNavigate();

  const [form, setForm] = useState<StudentFormData>({
    admission_number: "",
    first_name: "",
    middle_name: "",
    last_name: "",
    gender: "Male",
    date_of_birth: "",
    nationality: "",
    email: "",
    phone_number: "",
    address: "",
    admission_date: "",
  });

  const [loading, setLoading] = useState(false);

  const [error, setError] = useState("");

  function updateField(
    field: keyof StudentFormData,
    value: string,
  ) {
    setForm((current) => ({
      ...current,
      [field]: value,
    }) as StudentFormData);
  }

  async function handleSubmit(
    event: FormEvent<HTMLFormElement>,
  ) {
    event.preventDefault();

    setLoading(true);
    setError("");

    try {
      const student = await studentApi.create(form);

      navigate(`/students/${student.student_id}`);
    } catch (err) {
      setError(
        normalizeApiError(err).message,
      );
    } finally {
      setLoading(false);
    }
  }

  return (
    <section>
      <div className="page-header">
        <div>
          <h1>Add Student</h1>
        </div>

        <Link to="/students">
          Back to Students
        </Link>
      </div>

      {error && (
        <div className="error-message">
          {error}
        </div>
      )}

      <form
        className="form-card"
        onSubmit={handleSubmit}
      >
        <label>
          Admission Number

          <input
            value={form.admission_number}
            onChange={(event) =>
              updateField(
                "admission_number",
                event.target.value,
              )
            }
            required
          />
        </label>

        <label>
          First Name

          <input
            value={form.first_name}
            onChange={(event) =>
              updateField(
                "first_name",
                event.target.value,
              )
            }
            required
          />
        </label>

        <label>
          Middle Name

          <input
            value={form.middle_name}
            onChange={(event) =>
              updateField(
                "middle_name",
                event.target.value,
              )
            }
          />
        </label>

        <label>
          Last Name

          <input
            value={form.last_name}
            onChange={(event) =>
              updateField(
                "last_name",
                event.target.value,
              )
            }
            required
          />
        </label>

        <label>
          Gender

          <select
            value={form.gender}
            onChange={(event) =>
              updateField(
                "gender",
                event.target.value,
              )
            }
            required
          >
            <option value="MALE">
              Male
            </option>

            <option value="FEMALE">
              Female
            </option>

            <option value="OTHER">
              Other
            </option>
          </select>
        </label>

        <label>
          Date of Birth

          <input
            type="date"
            value={form.date_of_birth}
            onChange={(event) =>
              updateField(
                "date_of_birth",
                event.target.value,
              )
            }
          />
        </label>

        <label>
          Nationality

          <input
            value={form.nationality}
            onChange={(event) =>
              updateField(
                "nationality",
                event.target.value,
              )
            }
          />
        </label>

        <label>
          Email

          <input
            type="email"
            value={form.email}
            onChange={(event) =>
              updateField(
                "email",
                event.target.value,
              )
            }
          />
        </label>

        <label>
          Phone Number

          <input
            value={form.phone_number}
            onChange={(event) =>
              updateField(
                "phone_number",
                event.target.value,
              )
            }
          />
        </label>

        <label>
          Address

          <textarea
            value={form.address}
            onChange={(event) =>
              updateField(
                "address",
                event.target.value,
              )
            }
          />
        </label>

        <label>
          Admission Date

          <input
            type="date"
            value={form.admission_date}
            onChange={(event) =>
              updateField(
                "admission_date",
                event.target.value,
              )
            }
          />
        </label>

        <button
          type="submit"
          disabled={loading}
        >
          {loading
            ? "Saving..."
            : "Create Student"}
        </button>
      </form>
    </section>
  );
}

export default StudentCreatePage;