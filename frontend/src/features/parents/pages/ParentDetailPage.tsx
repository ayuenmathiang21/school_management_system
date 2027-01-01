import {
  useCallback,
  useEffect,
  useMemo,
  useState,
} from "react";
import {
  Link,
  useNavigate,
  useParams,
} from "react-router-dom";
import {
  parentApi,
  studentParentApi,
} from "../../../api/services/parentApi";
import { studentApi } from "../../../api/studentApi";
import { normalizeApiError } from "../../../api/error";
import PermissionGate from "../../../components/auth/PermissionGate";
import { PERMISSIONS } from "../../../constants/permissions";
import LoadingState from "../../../components/common/LoadingState";
import type {
  Parent,
  ParentStudent,
  StudentParentRelationship,
} from "../../../types/parent";

export default function ParentDetailPage() {
  const { parentId } = useParams();
  const navigate = useNavigate();

  const [parent, setParent] = useState<Parent | null>(null);
  const [relations, setRelations] = useState<
    StudentParentRelationship[]
  >([]);
  const [students, setStudents] = useState<ParentStudent[]>([]);
  const [allStudents, setAllStudents] = useState<ParentStudent[]>([]);
  const [selectedStudent, setSelectedStudent] = useState("");
  const [newRelationship, setNewRelationship] =
    useState<Parent["relationship"]>("Guardian");
  const [newPrimary, setNewPrimary] = useState(false);
  const [newLivesWith, setNewLivesWith] = useState(true);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  const load = useCallback(async () => {
    if (!parentId) {
      return;
    }

    setLoading(true);
    setError("");

    try {
      const [p, rels, studentList] = await Promise.all([
        parentApi.retrieve(parentId),
        studentParentApi.list({ page_size: 100 }),
        studentApi.list({ page_size: 100 }),
      ]);

      const mine = rels.results.filter(
        (r) => r.parent.parent_id === parentId,
      );

      const ids = new Set(
        mine.map((r) => String(r.student)),
      );

      setParent(p);
      setRelations(mine);
      setAllStudents(studentList.results);

      setStudents(
        studentList.results
          .filter((student) =>
            ids.has(String(student.student_id)),
          )
          .map((student) => {
            const relation = mine.find(
              (r) =>
                String(r.student) ===
                String(student.student_id),
            );

            return {
              ...student,
              relationship: relation?.relationship,
              is_primary: relation?.is_primary,
              lives_with_student:
                relation?.lives_with_student,
            };
          }),
      );
    } catch (err) {
      setError(normalizeApiError(err).message);
    } finally {
      setLoading(false);
    }
  }, [parentId]);

  useEffect(() => {
    // Backend data loading intentionally updates component state.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  const relationMap = useMemo(
    () =>
      new Map(
        relations.map((relation) => [
          String(relation.student),
          relation,
        ]),
      ),
    [relations],
  );

  async function linkStudent() {
    if (!parentId || !selectedStudent) {
      return;
    }

    setBusy(true);
    setError("");

    try {
      await studentParentApi.create({
        student_id: selectedStudent,
        parent_id: parentId,
        relationship: newRelationship,
        is_primary: newPrimary,
        lives_with_student: newLivesWith,
      });

      setSelectedStudent("");
      setNewPrimary(false);
      setNewLivesWith(true);

      await load();
    } catch (err) {
      setError(normalizeApiError(err).message);
    } finally {
      setBusy(false);
    }
  }

  async function removeParent() {
    if (
      !parentId ||
      !window.confirm(
        "Delete this parent record? This will also remove its student relationships.",
      )
    ) {
      return;
    }

    setBusy(true);

    try {
      await parentApi.remove(parentId);
      navigate("/parents");
    } catch (err) {
      setError(normalizeApiError(err).message);
    } finally {
      setBusy(false);
    }
  }

  async function removeRelationship(id: number) {
    if (
      !window.confirm(
        "Remove this student-parent relationship?",
      )
    ) {
      return;
    }

    setBusy(true);

    try {
      await studentParentApi.remove(id);
      await load();
    } catch (err) {
      setError(normalizeApiError(err).message);
    } finally {
      setBusy(false);
    }
  }

  if (loading) {
    return <LoadingState />;
  }

  if (!parent) {
    return (
      <div className="alert alert-error">
        {error || "Parent not found."}
      </div>
    );
  }

  return (
    <section>
      <div className="page-header">
        <div>
          <h1>
            {parent.first_name} {parent.last_name}
          </h1>
          <p>
            {parent.relationship} · {parent.phone_number}
          </p>
        </div>

        <div className="detail-actions">
          <Link
            className="btn btn-secondary"
            to="/parents"
          >
            Back
          </Link>

          <PermissionGate
            permissions={[PERMISSIONS.STUDENTS]}
          >
            <Link
              className="btn btn-edit"
              to={`/parents/${parent.parent_id}/edit`}
            >
              Edit
            </Link>

            <button
              className="btn danger-action"
              disabled={busy}
              onClick={() => void removeParent()}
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

      <div className="detail-grid">
        <section className="student-detail-card">
          <h2>Parent information</h2>

          <Info label="Gender" value={parent.gender} />
          <Info
            label="Relationship"
            value={parent.relationship}
          />
          <Info
            label="Phone"
            value={parent.phone_number}
          />
          <Info
            label="Alternative phone"
            value={parent.alternative_phone}
          />
          <Info label="Email" value={parent.email} />
          <Info
            label="Occupation"
            value={parent.occupation}
          />
          <Info
            label="Employer"
            value={parent.employer}
          />
          <Info
            label="National ID"
            value={parent.national_id}
          />
          <Info
            label="Emergency contact"
            value={
              parent.emergency_contact
                ? "Yes"
                : "No"
            }
          />
          <Info
            label="Address"
            value={parent.address}
          />
        </section>

        <section className="student-detail-card">
          <h2>Linked students</h2>

          <PermissionGate
            permissions={[PERMISSIONS.STUDENTS]}
          >
            <div className="link-student-form">
              <label>
                Student
                <select
                  value={selectedStudent}
                  onChange={(e) =>
                    setSelectedStudent(e.target.value)
                  }
                >
                  <option value="">
                    Select a student
                  </option>

                  {allStudents
                    .filter(
                      (student) =>
                        !relationMap.has(
                          String(student.student_id),
                        ),
                    )
                    .map((student) => (
                      <option
                        key={student.student_id}
                        value={student.student_id}
                      >
                        {student.admission_number} —{" "}
                        {student.first_name}{" "}
                        {student.last_name}
                      </option>
                    ))}
                </select>
              </label>

              <label>
                Relationship
                <select
                  value={newRelationship}
                  onChange={(e) =>
                    setNewRelationship(
                      e.target.value as Parent["relationship"],
                    )
                  }
                >
                  <option>Father</option>
                  <option>Mother</option>
                  <option>Guardian</option>
                </select>
              </label>

              <label className="checkbox-label">
                <input
                  type="checkbox"
                  checked={newPrimary}
                  onChange={(e) =>
                    setNewPrimary(e.target.checked)
                  }
                />
                Primary
              </label>

              <label className="checkbox-label">
                <input
                  type="checkbox"
                  checked={newLivesWith}
                  onChange={(e) =>
                    setNewLivesWith(e.target.checked)
                  }
                />
                Lives with student
              </label>

              <button
                className="btn btn-primary"
                disabled={busy || !selectedStudent}
                onClick={() => void linkStudent()}
              >
                Link student
              </button>
            </div>
          </PermissionGate>

          {students.length ? (
            <div className="related-grid">
              {students.map((student) => {
                const relation = relationMap.get(
                  String(student.student_id),
                );

                return (
                  <article
                    className="related-card"
                    key={student.student_id}
                  >
                    <h3>
                      {student.first_name}{" "}
                      {student.last_name}
                    </h3>

                    <p>
                      {student.admission_number}
                    </p>

                    <p>
                      {relation?.relationship ||
                        student.relationship}

                      {relation?.is_primary
                        ? " · Primary"
                        : ""}
                    </p>

                    <p>
                      {relation?.lives_with_student
                        ? "Lives with student"
                        : "Does not live with student"}
                    </p>

                    <Link
                      to={`/students/${student.student_id}`}
                    >
                      View student
                    </Link>

                    <PermissionGate
                      permissions={[
                        PERMISSIONS.STUDENTS,
                      ]}
                    >
                      {relation && (
                        <button
                          className="table-action danger-text"
                          disabled={busy}
                          onClick={() =>
                            void removeRelationship(
                              relation.id,
                            )
                          }
                        >
                          Remove relationship
                        </button>
                      )}
                    </PermissionGate>
                  </article>
                );
              })}
            </div>
          ) : (
            <div className="empty-state">
              No students are linked to this parent.
            </div>
          )}
        </section>
      </div>
    </section>
  );
}

function Info({
  label,
  value,
}: {
  label: string;
  value?: string | null;
}) {
  return (
    <div className="info-row">
      <span>{label}</span>
      <strong>{value || "—"}</strong>
    </div>
  );
}