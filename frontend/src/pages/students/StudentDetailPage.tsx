import {
  useEffect,
  useState,
} from "react";

import {
  Link,
  useNavigate,
  useParams,
} from "react-router-dom";

import { studentApi } from "../../api/studentApi";
import { normalizeApiError } from "../../api/error";
import PermissionGate from "../../components/auth/PermissionGate";
import { PERMISSIONS } from "../../constants/permissions";

import type {
  StudentDetail,
} from "../../types/student";

// ============================================================
// Tabs
// ============================================================

const tabs = [
  "Overview",
  "Parents",
  "Medical",
  "Documents",
  "Emergency Contacts",
  "Status History",
] as const;

type Tab = (typeof tabs)[number];

// ============================================================
// Student Actions
// ============================================================

type StudentAction =
  | "activate"
  | "suspend"
  | "withdraw"
  | "graduate";

// ============================================================
// Helpers
// ============================================================

function formatDate(
  value?: string | null,
) {
  if (!value) {
    return "—";
  }

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return value;
  }

  return date.toLocaleDateString();
}

function fullName(
  student: StudentDetail,
) {
  return [
    student.first_name,
    student.middle_name,
    student.last_name,
  ]
    .filter(Boolean)
    .join(" ");
}

// ============================================================
// Component
// ============================================================

export default function StudentDetailPage() {
  const { studentId } =
    useParams();

  const navigate =
    useNavigate();

  const [student, setStudent] =
    useState<StudentDetail | null>(
      null,
    );

  const [tab, setTab] =
    useState<Tab>("Overview");

  const [loading, setLoading] =
    useState(true);

  const [actionLoading, setActionLoading] =
    useState(false);

  const [error, setError] =
    useState("");

  // ==========================================================
  // Initial Student Load
  // ==========================================================

  useEffect(() => {
    let cancelled = false;

    const loadStudent = async () => {
      if (!studentId) {
        return;
      }

      try {
        const data =
          await studentApi.get(
            studentId,
          );

        if (cancelled) {
          return;
        }

        setStudent(data);
        setError("");
      } catch (err) {
        if (cancelled) {
          return;
        }

        setError(
          normalizeApiError(err)
            .message,
        );
      } finally {
        if (!cancelled) {
          setLoading(false);
        }
      }
    };

    void loadStudent();

    return () => {
      cancelled = true;
    };
  }, [studentId]);

  // ==========================================================
  // Retry Loading Student
  // ==========================================================

  async function retryLoad() {
    if (!studentId) {
      return;
    }

    setLoading(true);
    setError("");

    try {
      const data =
        await studentApi.get(
          studentId,
        );

      setStudent(data);
    } catch (err) {
      setError(
        normalizeApiError(err)
          .message,
      );
    } finally {
      setLoading(false);
    }
  }

  // ==========================================================
  // Run Student Action
  // ==========================================================

  async function runAction(
    action: StudentAction,
  ) {
    if (
      !studentId ||
      !student
    ) {
      return;
    }

    const messages: Record<
      StudentAction,
      string
    > = {
      activate:
        "Activate this student?",
      suspend:
        "Suspend this student?",
      withdraw:
        "Withdraw this student?",
      graduate:
        "Mark this student as graduated?",
    };

    if (
      !window.confirm(
        messages[action],
      )
    ) {
      return;
    }

    setActionLoading(true);
    setError("");

    try {
      switch (action) {
        case "activate":
          await studentApi.activate(
            studentId,
          );
          break;

        case "suspend":
          await studentApi.suspend(
            studentId,
          );
          break;

        case "withdraw":
          await studentApi.withdraw(
            studentId,
          );
          break;

        case "graduate":
          await studentApi.graduate(
            studentId,
          );
          break;
      }

      const data =
        await studentApi.get(
          studentId,
        );

      setStudent(data);
      setError("");
    } catch (err) {
      setError(
        normalizeApiError(err)
          .message,
      );
    } finally {
      setActionLoading(false);
    }
  }

  // ==========================================================
  // Delete Student
  // ==========================================================

  async function removeStudent() {
    if (!studentId) {
      return;
    }

    const confirmed =
      window.confirm(
        "Delete this student record? This cannot be undone.",
      );

    if (!confirmed) {
      return;
    }

    setActionLoading(true);
    setError("");

    try {
      await studentApi.remove(
        studentId,
      );

      navigate("/students");
    } catch (err) {
      setError(
        normalizeApiError(err)
          .message,
      );

      setActionLoading(false);
    }
  }

  // ==========================================================
  // Missing ID
  // ==========================================================

  if (!studentId) {
    return (
      <div className="alert alert-error">
        Student ID is missing.
      </div>
    );
  }

  // ==========================================================
  // Loading
  // ==========================================================

  if (loading) {
    return (
      <div className="loading-container">
        Loading student…
      </div>
    );
  }

  // ==========================================================
  // Error
  // ==========================================================

  if (
    error &&
    !student
  ) {
    return (
      <div className="alert alert-error">
        <p>
          {error}
        </p>

        <button
          type="button"
          className="btn btn-secondary"
          onClick={() => {
            void retryLoad();
          }}
        >
          Try Again
        </button>
      </div>
    );
  }

  // ==========================================================
  // Not Found
  // ==========================================================

  if (!student) {
    return (
      <div className="empty-state">
        Student not found.
      </div>
    );
  }

  const medical =
    student.medical_record;

  // ==========================================================
  // Render
  // ==========================================================

  return (
    <section className="student-detail-page">

      {/* ======================================================
          Header
      ====================================================== */}

      <div className="page-header">

        <div className="detail-heading">

          {student.photo ? (
              <img
                className="detail-avatar"
                src={student.photo}
                alt={fullName(student)}
                style={{
                  objectFit: "cover",
                  display: "block",
                }}
              />
            ) : (
              <div className="detail-avatar">
                {student.first_name?.charAt(0).toUpperCase()}
                {student.last_name?.charAt(0).toUpperCase()}
              </div>
            )}

          <div>

            <h1>
              {fullName(student)}
            </h1>

            <p>
              {student.admission_number}
              {" · "}
              {student.gender}
              {" · "}

              <span
                className={`status-badge status-${student.current_status.toLowerCase()}`}
              >
                {
                  student.current_status
                }
              </span>
            </p>

          </div>

        </div>

        <div className="detail-actions">

          <Link
            className="btn btn-secondary"
            to="/students"
          >
            Back
          </Link>

          <PermissionGate
            permissions={[
              PERMISSIONS.STUDENTS,
            ]}
          >
            <Link
              className="btn btn-edit"
              to={`/students/${student.student_id}/edit`}
            >
              Edit
            </Link>
          </PermissionGate>

        </div>

      </div>

      {/* ======================================================
          Error
      ====================================================== */}

      {error && (
        <div
          className="alert alert-error"
          role="alert"
        >
          {error}
        </div>
      )}

      {/* ======================================================
          Action Toolbar
      ====================================================== */}

      <PermissionGate
        permissions={[
          PERMISSIONS.STUDENTS,
        ]}
      >
        <div className="action-toolbar">

          <button
            type="button"
            disabled={
              actionLoading ||
              student.current_status ===
                "Active"
            }
            onClick={() =>
              void runAction(
                "activate",
              )
            }
          >
            Activate
          </button>

          <button
            type="button"
            disabled={
              actionLoading ||
              student.current_status ===
                "Suspended"
            }
            onClick={() =>
              void runAction(
                "suspend",
              )
            }
          >
            Suspend
          </button>

          <button
            type="button"
            disabled={
              actionLoading ||
              student.current_status ===
                "Withdrawn"
            }
            onClick={() =>
              void runAction(
                "withdraw",
              )
            }
          >
            Withdraw
          </button>

          <button
            type="button"
            disabled={
              actionLoading ||
              student.current_status ===
                "Graduated"
            }
            onClick={() =>
              void runAction(
                "graduate",
              )
            }
          >
            Graduate
          </button>

          <button
            type="button"
            className="danger-action"
            disabled={
              actionLoading
            }
            onClick={() =>
              void removeStudent()
            }
          >
            Delete
          </button>

        </div>
      </PermissionGate>

      {/* ======================================================
          Tabs
      ====================================================== */}

      <div
        className="student-tabs"
        role="tablist"
        aria-label="Student information"
      >
        <div>

          {tabs.map(
            (item) => (
              <button
                key={item}
                type="button"
                className={
                  tab === item
                    ? "active"
                    : ""
                }
                role="tab"
                aria-selected={
                  tab === item
                }
                onClick={() =>
                  setTab(item)
                }
              >
                {item}
              </button>
            ),
          )}

        </div>
      </div>

      {/* ======================================================
          Detail Card
      ====================================================== */}

      <div className="student-detail-card">

        {/* ====================================================
            Overview
        ==================================================== */}

        {tab === "Overview" && (
          <div className="detail-grid">

            <section>

              <h2>
                Personal Information
              </h2>

              <Info
                label="Admission number"
                value={
                  student.admission_number
                }
              />

              <Info
                label="Date of birth"
                value={formatDate(
                  student.date_of_birth,
                )}
              />

              <Info
                label="Place of birth"
                value={
                  student.place_of_birth
                }
              />

              <Info
                label="Nationality"
                value={
                  student.nationality
                }
              />

              <Info
                label="Religion"
                value={
                  student.religion
                }
              />

              <Info
                label="Blood group"
                value={
                  student.blood_group
                }
              />

            </section>

            <section>

              <h2>
                Contact Information
              </h2>

              <Info
                label="Email"
                value={
                  student.email
                }
              />

              <Info
                label="Phone"
                value={
                  student.phone_number
                }
              />

              <Info
                label="Address"
                value={[
                  student.address,
                  student.city,
                  student.state,
                  student.country,
                ]
                  .filter(Boolean)
                  .join(", ")}
              />

              <Info
                label="Admission date"
                value={formatDate(
                  student.admission_date,
                )}
              />

              <Info
                label="Created"
                value={formatDate(
                  student.created_at,
                )}
              />

              <Info
                label="Last updated"
                value={formatDate(
                  student.updated_at,
                )}
              />

            </section>

          </div>
        )}

        {/* ====================================================
            Parents
        ==================================================== */}

        {tab === "Parents" && (
          <div>

            <h2>
              Parents / Guardians
            </h2>

            {student.parents.length ? (
              <div className="related-grid">

                {student.parents.map(
                  (parent) => (
                    <article
                      className="related-card"
                      key={
                        parent.parent_id
                      }
                    >

                      <h3>
                        {
                          parent.first_name
                        }{" "}
                        {
                          parent.last_name
                        }
                      </h3>

                      <p>
                        {
                          parent.relationship
                        }

                        {parent.emergency_contact
                          ? " · Emergency contact"
                          : ""}
                      </p>

                      <p>
                        {
                          parent.phone_number
                        }
                      </p>

                      <p>
                        {
                          parent.email ||
                          "No email"
                        }
                      </p>

                      <p>
                        {
                          parent.address ||
                          "No address"
                        }
                      </p>

                    </article>
                  ),
                )}

              </div>
            ) : (
              <div className="empty-state">
                No parents or
                guardians are linked
                to this student.
              </div>
            )}

          </div>
        )}

        {/* ====================================================
            Medical
        ==================================================== */}

        {tab === "Medical" && (
          <div>

            <h2>
              Medical Record
            </h2>

            {medical ? (
              <div className="detail-grid">

                <section>

                  <Info
                    label="Blood group"
                    value={
                      medical.blood_group
                    }
                  />

                  <Info
                    label="Allergies"
                    value={
                      medical.allergies
                    }
                  />

                  <Info
                    label="Chronic conditions"
                    value={
                      medical.chronic_conditions
                    }
                  />

                  <Info
                    label="Disabilities"
                    value={
                      medical.disabilities
                    }
                  />

                </section>

                <section>

                  <Info
                    label="Medications"
                    value={
                      medical.medications
                    }
                  />

                  <Info
                    label="Doctor"
                    value={
                      medical.doctor_name
                    }
                  />

                  <Info
                    label="Doctor phone"
                    value={
                      medical.doctor_phone
                    }
                  />

                  <Info
                    label="Emergency notes"
                    value={
                      medical.emergency_notes
                    }
                  />

                </section>

              </div>
            ) : (
              <div className="empty-state">
                No medical record
                has been created
                for this student.
              </div>
            )}

          </div>
        )}

        {/* ====================================================
            Documents
        ==================================================== */}

        {tab === "Documents" && (
          <div>

            <h2>
              Documents
            </h2>

            {student.documents.length ? (
              <div className="related-grid">

                {student.documents.map(
                  (doc) => (
                    <article
                      className="related-card"
                      key={
                        doc.document_id
                      }
                    >

                      <h3>
                        {
                          doc.document_name
                        }
                      </h3>

                      <p>
                        {
                          doc.document_type
                        }
                      </p>

                      <p>
                        Issued:{" "}
                        {formatDate(
                          doc.issue_date,
                        )}
                        {" · "}
                        Expires:{" "}
                        {formatDate(
                          doc.expiry_date,
                        )}
                      </p>

                      <a
                        href={
                          doc.document_file
                        }
                        target="_blank"
                        rel="noreferrer"
                      >
                        Open document
                      </a>

                    </article>
                  ),
                )}

              </div>
            ) : (
              <div className="empty-state">
                No documents have
                been uploaded.
              </div>
            )}

          </div>
        )}

        {/* ====================================================
            Emergency Contacts
        ==================================================== */}

        {tab === "Emergency Contacts" && (
          <div>

            <h2>
              Emergency Contacts
            </h2>

            {student.emergency_contacts
              .length ? (
              <div className="related-grid">

                {student.emergency_contacts.map(
                  (contact) => (
                    <article
                      className="related-card"
                      key={
                        contact.contact_id
                      }
                    >

                      <h3>
                        {contact.name}
                      </h3>

                      <p>
                        {
                          contact.relationship ||
                          "Contact"
                        }
                      </p>

                      <p>
                        {
                          contact.phone_number ||
                          "No phone"
                        }
                      </p>

                      {contact.alternative_phone && (
                        <p>
                          {
                            contact.alternative_phone
                          }
                        </p>
                      )}

                      <p>
                        {
                          contact.email ||
                          "No email"
                        }
                      </p>

                      <p>
                        {
                          contact.address ||
                          "No address"
                        }
                      </p>

                    </article>
                  ),
                )}

              </div>
            ) : (
              <div className="empty-state">
                No emergency
                contacts have been
                added.
              </div>
            )}

          </div>
        )}

        {/* ====================================================
            Status History
        ==================================================== */}

        {tab === "Status History" && (
          <div>

            <h2>
              Status History
            </h2>

            {student.status_history
              .length ? (
              <div className="timeline">

                {student.status_history.map(
                  (entry) => (
                    <article
                      key={entry.id}
                    >

                      <span
                        className={`status-badge status-${entry.status.toLowerCase()}`}
                      >
                        {
                          entry.status
                        }
                      </span>

                      <strong>
                        {formatDate(
                          entry.effective_date,
                        )}
                      </strong>

                      <p>
                        {
                          entry.reason ||
                          "No reason provided."
                        }
                      </p>

                      <small>
                        Changed by:{" "}
                        {
                          entry.changed_by_name ||
                          entry.changed_by ||
                          "System"
                        }
                      </small>

                    </article>
                  ),
                )}

              </div>
            ) : (
              <div className="empty-state">
                No status history
                is available.
              </div>
            )}

          </div>
        )}

      </div>

    </section>
  );
}

// ============================================================
// Info Component
// ============================================================

function Info({
  label,
  value,
}: {
  label: string;
  value?: string | null;
}) {
  return (
    <div className="info-row">

      <span>
        {label}
      </span>

      <strong>
        {value || "—"}
      </strong>

    </div>
  );
}