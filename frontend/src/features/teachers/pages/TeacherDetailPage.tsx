import {
  useCallback,
  useEffect,
  useState,
} from "react";

import type { FormEvent } from "react";

import {
  Link,
  useNavigate,
  useParams,
} from "react-router-dom";

import { normalizeApiError } from "../../../api/error";

import {
  teacherActionsApi,
  teacherAcademicApi,
  teacherApi,
  teacherDocumentApi,
  teacherEmergencyContactApi,
  teacherExperienceApi,
  teacherQualificationApi,
} from "../../../api/services/teacherApi";

import type {
  TeacherClassAssignment,
  TeacherSubjectAssignment,
  TeacherTimetable,
} from "../../../api/services/teacherApi";

import PermissionGate from "../../../components/auth/PermissionGate";
import { PERMISSIONS } from "../../../constants/permissions";
import LoadingState from "../../../components/common/LoadingState";

import type {
  TeacherDetail,
} from "../../../types/teacher";

/* =========================================================
   Types
   ========================================================= */

type Tab =
  | "overview"
  | "qualifications"
  | "experience"
  | "documents"
  | "contacts"
  | "history"
  | "assignments"
  | "timetable";

type TeacherStatusAction =
  | "activate"
  | "suspend"
  | "resign"
  | "retire"
  | "terminate";

type AcademicData = {
  subjects: TeacherSubjectAssignment[];
  classes: TeacherClassAssignment[];
  timetable: TeacherTimetable[];
};

/* =========================================================
   Teacher Detail Page
   ========================================================= */

export default function TeacherDetailPage() {
  const { teacherId } = useParams();
  const navigate = useNavigate();

  const [teacher, setTeacher] =
    useState<TeacherDetail | null>(null);

  const [tab, setTab] =
    useState<Tab>("overview");

  const [academic, setAcademic] =
    useState<AcademicData>({
      subjects: [],
      classes: [],
      timetable: [],
    });

  const [loading, setLoading] =
    useState(true);

  const [error, setError] =
    useState("");

  const [busy, setBusy] =
    useState(false);

  /* =======================================================
     Load teacher
     ======================================================= */

  const load = useCallback(async () => {
    if (!teacherId) {
      setLoading(false);
      return;
    }

    setLoading(true);
    setError("");

    try {
      const [
        teacherResult,
        subjectsResult,
        classesResult,
        timetableResult,
      ] = await Promise.all([
        teacherApi.retrieve(teacherId),

        teacherAcademicApi.subjectAssignments(
          teacherId,
        ),

        teacherAcademicApi.classAssignments(
          teacherId,
        ),

        teacherAcademicApi.timetable(
          teacherId,
        ),
      ]);

      setTeacher(teacherResult);

      setAcademic({
        subjects: subjectsResult.results,
        classes: classesResult.results,
        timetable: timetableResult.results,
      });
    } catch (err) {
      setError(
        normalizeApiError(err).message,
      );
    } finally {
      setLoading(false);
    }
  }, [teacherId]);

  /*
   * The timeout prevents the React 19
   * set-state-in-effect rule from treating
   * the initial state updates inside load()
   * as synchronous effect updates.
   */
  useEffect(() => {
    const timer = window.setTimeout(() => {
      void load();
    }, 0);

    return () => {
      window.clearTimeout(timer);
    };
  }, [load]);

  /* =======================================================
     Delete teacher
     ======================================================= */

  async function remove() {
    if (
      !teacherId ||
      !window.confirm(
        "Delete this teacher record?",
      )
    ) {
      return;
    }

    setBusy(true);

    try {
      await teacherApi.remove(teacherId);
      navigate("/teachers");
    } catch (err) {
      setError(
        normalizeApiError(err).message,
      );
    } finally {
      setBusy(false);
    }
  }

  /* =======================================================
     Teacher status action
     ======================================================= */

  async function statusAction(
    kind: TeacherStatusAction,
  ) {
    if (
      !teacherId ||
      !window.confirm(
        `Confirm ${kind} this teacher?`,
      )
    ) {
      return;
    }

    setBusy(true);

    try {
      const effective_date =
        new Date()
          .toISOString()
          .slice(0, 10);

      if (kind === "activate") {
        await teacherActionsApi.activate(
          teacherId,
          effective_date,
        );
      } else {
        await teacherActionsApi[kind](
          teacherId,
          {
            reason:
              `${kind} action from administration`,
            effective_date,
          },
        );
      }

      await load();
    } catch (err) {
      setError(
        normalizeApiError(err).message,
      );
    } finally {
      setBusy(false);
    }
  }

  /* =======================================================
     Loading / not found
     ======================================================= */

  if (loading) {
    return <LoadingState />;
  }

  if (!teacher) {
    return (
      <div className="alert alert-error">
        {error || "Teacher not found."}
      </div>
    );
  }

  /* =======================================================
     Tabs
     ======================================================= */

  const tabs: [Tab, string][] = [
    ["overview", "Overview"],
    ["qualifications", "Qualifications"],
    ["experience", "Experience"],
    ["documents", "Documents"],
    ["contacts", "Emergency contacts"],
    ["history", "Status history"],
    ["assignments", "Assignments"],
    ["timetable", "Timetable"],
  ];

  return (
    <section>
      <div className="page-header">
        <div>
          <h1>
            {teacher.first_name}{" "}
            {teacher.middle_name || ""}{" "}
            {teacher.last_name}
          </h1>

          <p>
            {teacher.employee_number} ·{" "}
            {teacher.designation} ·{" "}
            {teacher.department}
          </p>
        </div>

        <div className="detail-actions">
          <Link
            className="btn btn-secondary"
            to="/teachers"
          >
            Back
          </Link>

          <PermissionGate
            permissions={[
              PERMISSIONS.TEACHERS,
            ]}
          >
            <Link
              className="btn btn-edit"
              to={`/teachers/${teacher.teacher_id}/edit`}
            >
              Edit
            </Link>

            <button
              className="btn danger-action"
              disabled={busy}
              onClick={() => void remove()}
            >
              Delete
            </button>
          </PermissionGate>
        </div>
      </div>

      {error && (
        <div className="alert alert-error">
          {error}
        </div>
      )}

      <div
        className="tabs"
        role="tablist"
      >
        {tabs.map(([id, label]) => (
          <button
            key={id}
            className={
              tab === id
                ? "tab active"
                : "tab"
            }
            onClick={() => setTab(id)}
            type="button"
          >
            {label}
          </button>
        ))}
      </div>

      {tab === "overview" && (
        <Overview
          teacher={teacher}
          onAction={statusAction}
          busy={busy}
        />
      )}

      {tab === "qualifications" && (
        <Qualifications
          teacher={teacher}
          reload={load}
        />
      )}

      {tab === "experience" && (
        <Experience
          teacher={teacher}
          reload={load}
        />
      )}

      {tab === "documents" && (
        <Documents
          teacher={teacher}
          reload={load}
        />
      )}

      {tab === "contacts" && (
        <Contacts
          teacher={teacher}
          reload={load}
        />
      )}

      {tab === "history" && (
        <History teacher={teacher} />
      )}

      {tab === "assignments" && (
        <Assignments
          academic={academic}
        />
      )}

      {tab === "timetable" && (
        <Timetable
          rows={academic.timetable}
        />
      )}
    </section>
  );
}

/* =========================================================
   Overview
   ========================================================= */

function Overview({
  teacher,
  onAction,
  busy,
}: {
  teacher: TeacherDetail;
  onAction: (
    action: TeacherStatusAction,
  ) => void;
  busy: boolean;
}) {
  return (
    <div className="detail-grid">
      <section className="student-detail-card">
        <h2>Personal information</h2>

        <Info
          l="Employee number"
          v={teacher.employee_number}
        />

        <Info
          l="Gender"
          v={teacher.gender}
        />

        <Info
          l="Date of birth"
          v={teacher.date_of_birth}
        />

        <Info
          l="Nationality"
          v={teacher.nationality}
        />

        <Info
          l="National ID"
          v={teacher.national_id}
        />

        <Info
          l="Email"
          v={teacher.email}
        />

        <Info
          l="Phone"
          v={teacher.phone_number}
        />

        <Info
          l="Alternative phone"
          v={teacher.alternative_phone}
        />

        <Info
          l="Address"
          v={[
            teacher.address,
            teacher.city,
            teacher.state,
            teacher.country,
          ]
            .filter(Boolean)
            .join(", ")}
        />
      </section>

      <section className="student-detail-card">
        <h2>Employment</h2>

        <Info
          l="Designation"
          v={teacher.designation}
        />

        <Info
          l="Department"
          v={teacher.department}
        />

        <Info
          l="Employment date"
          v={teacher.employment_date}
        />

        <Info
          l="Employment type"
          v={teacher.employment_type}
        />

        <Info
          l="Salary"
          v={String(teacher.salary)}
        />

        <Info
          l="Status"
          v={teacher.status}
        />

        <div className="form-actions">
          <PermissionGate
            permissions={[
              PERMISSIONS.TEACHERS,
            ]}
          >
            <button
              type="button"
              className="btn btn-primary"
              disabled={busy}
              onClick={() =>
                onAction("activate")
              }
            >
              Activate
            </button>

            <button
              type="button"
              className="btn btn-secondary"
              disabled={busy}
              onClick={() =>
                onAction("suspend")
              }
            >
              Suspend
            </button>

            <button
              type="button"
              className="btn btn-secondary"
              disabled={busy}
              onClick={() =>
                onAction("resign")
              }
            >
              Resign
            </button>

            <button
              type="button"
              className="btn btn-secondary"
              disabled={busy}
              onClick={() =>
                onAction("retire")
              }
            >
              Retire
            </button>

            <button
              type="button"
              className="btn danger-action"
              disabled={busy}
              onClick={() =>
                onAction("terminate")
              }
            >
              Terminate
            </button>
          </PermissionGate>
        </div>
      </section>
    </div>
  );
}

/* =========================================================
   Qualifications
   ========================================================= */

function Qualifications({
  teacher,
  reload,
}: {
  teacher: TeacherDetail;
  reload: () => Promise<void>;
}) {
  const [f, setF] = useState({
    qualification: "",
    institution: "",
    specialization: "",
    graduation_year: "",
  });

  const [busy, setBusy] =
    useState(false);

  async function add(
    e: FormEvent<HTMLFormElement>,
  ) {
    e.preventDefault();
    setBusy(true);

    try {
      await teacherQualificationApi.create({
        teacher: teacher.teacher_id,
        ...f,
        graduation_year:
          Number(f.graduation_year),
      });

      setF({
        qualification: "",
        institution: "",
        specialization: "",
        graduation_year: "",
      });

      await reload();
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="student-detail-card">
      <h2>Qualifications</h2>

      <PermissionGate
        permissions={[
          PERMISSIONS.TEACHERS,
        ]}
      >
        <form
          className="form-grid"
          onSubmit={add}
        >
          <input
            required
            placeholder="Qualification"
            value={f.qualification}
            onChange={(e) =>
              setF({
                ...f,
                qualification:
                  e.target.value,
              })
            }
          />

          <input
            required
            placeholder="Institution"
            value={f.institution}
            onChange={(e) =>
              setF({
                ...f,
                institution:
                  e.target.value,
              })
            }
          />

          <input
            placeholder="Specialization"
            value={f.specialization}
            onChange={(e) =>
              setF({
                ...f,
                specialization:
                  e.target.value,
              })
            }
          />

          <input
            required
            type="number"
            placeholder="Graduation year"
            value={f.graduation_year}
            onChange={(e) =>
              setF({
                ...f,
                graduation_year:
                  e.target.value,
              })
            }
          />

          <button
            type="submit"
            className="btn btn-primary"
            disabled={busy}
          >
            Add qualification
          </button>
        </form>
      </PermissionGate>

      <div className="related-grid">
        {teacher.qualifications.map(
          (q) => (
            <article
              className="related-card"
              key={q.qualification_id}
            >
              <h3>{q.qualification}</h3>
              <p>{q.institution}</p>

              <p>
                {q.specialization || "—"} ·{" "}
                {q.graduation_year}
              </p>
            </article>
          ),
        )}
      </div>
    </section>
  );
}

/* =========================================================
   Experience
   ========================================================= */

function Experience({
  teacher,
  reload,
}: {
  teacher: TeacherDetail;
  reload: () => Promise<void>;
}) {
  const [f, setF] = useState({
    employer: "",
    position: "",
    start_date: "",
    end_date: "",
    responsibilities: "",
  });

  async function add(
    e: FormEvent<HTMLFormElement>,
  ) {
    e.preventDefault();

    await teacherExperienceApi.create({
      teacher: teacher.teacher_id,
      ...f,
      end_date:
        f.end_date || null,
    });

    setF({
      employer: "",
      position: "",
      start_date: "",
      end_date: "",
      responsibilities: "",
    });

    await reload();
  }

  return (
    <section className="student-detail-card">
      <h2>Experience</h2>

      <PermissionGate
        permissions={[
          PERMISSIONS.TEACHERS,
        ]}
      >
        <form
          className="form-grid"
          onSubmit={add}
        >
          <input
            required
            placeholder="Employer"
            value={f.employer}
            onChange={(e) =>
              setF({
                ...f,
                employer:
                  e.target.value,
              })
            }
          />

          <input
            required
            placeholder="Position"
            value={f.position}
            onChange={(e) =>
              setF({
                ...f,
                position:
                  e.target.value,
              })
            }
          />

          <input
            required
            type="date"
            value={f.start_date}
            onChange={(e) =>
              setF({
                ...f,
                start_date:
                  e.target.value,
              })
            }
          />

          <input
            type="date"
            value={f.end_date}
            onChange={(e) =>
              setF({
                ...f,
                end_date:
                  e.target.value,
              })
            }
          />

          <input
            placeholder="Responsibilities"
            value={f.responsibilities}
            onChange={(e) =>
              setF({
                ...f,
                responsibilities:
                  e.target.value,
              })
            }
          />

          <button
            type="submit"
            className="btn btn-primary"
          >
            Add experience
          </button>
        </form>
      </PermissionGate>

      {teacher.experiences.map(
        (x) => (
          <div
            className="info-row"
            key={x.experience_id}
          >
            <span>
              {x.employer} ·{" "}
              {x.position}
            </span>

            <strong>
              {x.start_date} —{" "}
              {x.end_date || "Present"}
            </strong>
          </div>
        ),
      )}
    </section>
  );
}

/* =========================================================
   Documents
   ========================================================= */

function Documents({
  teacher,
  reload,
}: {
  teacher: TeacherDetail;
  reload: () => Promise<void>;
}) {
  const [file, setFile] =
    useState<File | null>(null);

  const [name, setName] =
    useState("");

  const [type, setType] =
    useState("Other");

  const [busy, setBusy] =
    useState(false);

  async function add(
    e: FormEvent<HTMLFormElement>,
  ) {
    e.preventDefault();

    if (!file) {
      return;
    }

    setBusy(true);

    try {
      const fd = new FormData();

      fd.append(
        "teacher",
        teacher.teacher_id,
      );

      fd.append(
        "document_name",
        name || file.name,
      );

      fd.append(
        "document_type",
        type,
      );

      fd.append(
        "file",
        file,
      );

      await teacherDocumentApi.create(fd);

      setFile(null);
      setName("");

      await reload();
    } finally {
      setBusy(false);
    }
  }

  return (
    <section className="student-detail-card">
      <h2>Documents</h2>

      <PermissionGate
        permissions={[
          PERMISSIONS.TEACHERS,
        ]}
      >
        <form
          className="form-grid"
          onSubmit={add}
        >
          <input
            placeholder="Document name"
            value={name}
            onChange={(e) =>
              setName(e.target.value)
            }
          />

          <select
            value={type}
            onChange={(e) =>
              setType(e.target.value)
            }
          >
            <option>
              Employment Contract
            </option>

            <option>
              Degree Certificate
            </option>

            <option>
              Academic Transcript
            </option>

            <option>
              Teaching License
            </option>

            <option>
              Curriculum Vitae
            </option>

            <option>
              Passport
            </option>

            <option>
              National ID
            </option>

            <option>
              Police Clearance
            </option>

            <option>Other</option>
          </select>

          <input
            required
            type="file"
            onChange={(e) =>
              setFile(
                e.target.files?.[0] ||
                  null,
              )
            }
          />

          <button
            type="submit"
            className="btn btn-primary"
            disabled={
              busy || !file
            }
          >
            Upload
          </button>
        </form>
      </PermissionGate>

      {teacher.documents.map(
        (d) => (
          <div
            className="info-row"
            key={d.document_id}
          >
            <span>
              {d.document_name}
            </span>

            <a
              href={d.file}
              target="_blank"
              rel="noreferrer"
            >
              Open
            </a>
          </div>
        ),
      )}
    </section>
  );
}

/* =========================================================
   Emergency contacts
   ========================================================= */

function Contacts({
  teacher,
  reload,
}: {
  teacher: TeacherDetail;
  reload: () => Promise<void>;
}) {
  const [f, setF] = useState({
    full_name: "",
    relationship: "",
    phone_number: "",
    email: "",
    address: "",
  });

  async function add(
    e: FormEvent<HTMLFormElement>,
  ) {
    e.preventDefault();

    await teacherEmergencyContactApi.create({
      teacher: teacher.teacher_id,
      ...f,
      email: f.email || null,
    });

    setF({
      full_name: "",
      relationship: "",
      phone_number: "",
      email: "",
      address: "",
    });

    await reload();
  }

  return (
    <section className="student-detail-card">
      <h2>Emergency contacts</h2>

      <PermissionGate
        permissions={[
          PERMISSIONS.TEACHERS,
        ]}
      >
        <form
          className="form-grid"
          onSubmit={add}
        >
          <input
            required
            placeholder="Full name"
            value={f.full_name}
            onChange={(e) =>
              setF({
                ...f,
                full_name:
                  e.target.value,
              })
            }
          />

          <input
            required
            placeholder="Relationship"
            value={f.relationship}
            onChange={(e) =>
              setF({
                ...f,
                relationship:
                  e.target.value,
              })
            }
          />

          <input
            required
            placeholder="Phone"
            value={f.phone_number}
            onChange={(e) =>
              setF({
                ...f,
                phone_number:
                  e.target.value,
              })
            }
          />

          <input
            type="email"
            placeholder="Email"
            value={f.email}
            onChange={(e) =>
              setF({
                ...f,
                email:
                  e.target.value,
              })
            }
          />

          <button
            type="submit"
            className="btn btn-primary"
          >
            Add contact
          </button>
        </form>
      </PermissionGate>

      {teacher.emergency_contacts.map(
        (c) => (
          <div
            className="info-row"
            key={c.contact_id}
          >
            <span>
              {c.full_name} ·{" "}
              {c.relationship}
            </span>

            <strong>
              {c.phone_number}
            </strong>
          </div>
        ),
      )}
    </section>
  );
}

/* =========================================================
   Status history
   ========================================================= */

function History({
  teacher,
}: {
  teacher: TeacherDetail;
}) {
  return (
    <section className="student-detail-card">
      <h2>Status history</h2>

      {teacher.status_history.map(
        (h) => (
          <div
            className="info-row"
            key={h.history_id}
          >
            <span>
              {h.status} ·{" "}
              {h.reason ||
                "No reason"}
            </span>

            <strong>
              {h.effective_date}
            </strong>
          </div>
        ),
      )}
    </section>
  );
}

/* =========================================================
   Assignments
   ========================================================= */

function Assignments({
  academic,
}: {
  academic: AcademicData;
}) {
  return (
    <div className="detail-grid">
      <section className="student-detail-card">
        <h2>Subject assignments</h2>

        {academic.subjects.map(
          (x) => (
            <div
              className="info-row"
              key={x.assignment_id}
            >
              <span>
                {x.subject_name ||
                  x.subject ||
                  "—"}
              </span>

              <strong>
                {x.class_name ||
                  x.school_class ||
                  "—"}{" "}
                ·{" "}
                {x.section_name ||
                  x.section ||
                  "—"}
              </strong>
            </div>
          ),
        )}
      </section>

      <section className="student-detail-card">
        <h2>Class assignments</h2>

        {academic.classes.map(
          (x) => (
            <div
              className="info-row"
              key={x.assignment_id}
            >
              <span>
                {x.class_name ||
                  x.school_class ||
                  "—"}
              </span>

              <strong>
                {x.section_name ||
                  x.section ||
                  "—"}
              </strong>
            </div>
          ),
        )}
      </section>
    </div>
  );
}

/* =========================================================
   Timetable
   ========================================================= */

function Timetable({
  rows,
}: {
  rows: TeacherTimetable[];
}) {
  return (
    <section className="student-detail-card">
      <h2>Timetable</h2>

      {rows.length ? (
        <div className="table-card">
          <table>
            <thead>
              <tr>
                <th>Day</th>
                <th>Time</th>
                <th>Subject</th>
                <th>Class</th>
                <th>Section</th>
                <th>Room</th>
              </tr>
            </thead>

            <tbody>
              {rows.map((r) => (
                <tr
                  key={
                    r.timetable_id
                  }
                >
                  <td>
                    {r.weekday ||
                      "—"}
                  </td>

                  <td>
                    {r.start_time ||
                      "—"}{" "}
                    —{" "}
                    {r.end_time ||
                      "—"}
                  </td>

                  <td>
                    {r.subject_name ||
                      r.subject ||
                      "—"}
                  </td>

                  <td>
                    {r.class_name ||
                      r.school_class ||
                      "—"}
                  </td>

                  <td>
                    {r.section_name ||
                      r.section ||
                      "—"}
                  </td>

                  <td>
                    {r.classroom_name ||
                      r.classroom ||
                      "—"}
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      ) : (
        <div className="empty-state">
          No timetable entries
          found.
        </div>
      )}
    </section>
  );
}

/* =========================================================
   Info
   ========================================================= */

function Info({
  l,
  v,
}: {
  l: string;
  v?: string | null;
}) {
  return (
    <div className="info-row">
      <span>{l}</span>
      <strong>{v || "—"}</strong>
    </div>
  );
}