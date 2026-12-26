import {
    useState,
} from "react";
import type { SyntheticEvent } from "react";

import type {
    Student,
    Gender,
    BloodGroup,
} from "../../types/student";

// ============================================================
// Props
// ============================================================

interface StudentFormProps {
    initialStudent?: Student;
    loading?: boolean;
    onSubmit: (
        data: FormData
    ) => Promise<void>;
    onCancel: () => void;
}

// ============================================================
// Form State
// ============================================================

interface StudentFormState {
    admissionNumber: string;
    firstName: string;
    middleName: string;
    lastName: string;
    gender: Gender | "";
    dateOfBirth: string;
    placeOfBirth: string;
    nationality: string;
    religion: string;
    bloodGroup: BloodGroup | "";
    email: string;
    phoneNumber: string;
    address: string;
    city: string;
    state: string;
    country: string;
    admissionDate: string;
    currentStatus: Student["current_status"];
    photo: File | null;
}

// ============================================================
// Initial Form State
// ============================================================

function createInitialFormState(
    student?: Student,
): StudentFormState {
    if (!student) {
        return {
            admissionNumber: "",
            firstName: "",
            middleName: "",
            lastName: "",
            gender: "",
            dateOfBirth: "",
            placeOfBirth: "",
            nationality: "",
            religion: "",
            bloodGroup: "",
            email: "",
            phoneNumber: "",
            address: "",
            city: "",
            state: "",
            country: "",
            admissionDate: "",
            currentStatus: "Registered",
            photo: null,
        };
    }

    return {
        admissionNumber:
            student.admission_number,

        firstName:
            student.first_name,

        middleName:
            student.middle_name || "",

        lastName:
            student.last_name,

        gender:
            student.gender,

        dateOfBirth:
            student.date_of_birth || "",

        placeOfBirth:
            student.place_of_birth || "",

        nationality:
            student.nationality || "",

        religion:
            student.religion || "",

        bloodGroup:
            student.blood_group || "",

        email:
            student.email || "",

        phoneNumber:
            student.phone_number || "",

        address:
            student.address || "",

        city:
            student.city || "",

        state:
            student.state || "",

        country:
            student.country || "",

        admissionDate:
            student.admission_date || "",

        currentStatus:
            student.current_status,

        photo: null,
    };
}

// ============================================================
// Component Wrapper
//
// The key causes the inner form to be recreated when switching
// between create mode and a different student.
// This avoids synchronizing props into state with useEffect.
// ============================================================

function StudentForm({
    initialStudent,
    loading = false,
    onSubmit,
    onCancel,
}: StudentFormProps) {
    const formKey =
        initialStudent?.student_id ?? "new-student";

    return (
        <StudentFormFields
            key={formKey}
            initialStudent={initialStudent}
            loading={loading}
            onSubmit={onSubmit}
            onCancel={onCancel}
        />
    );
}

// ============================================================
// Form Fields
// ============================================================

function StudentFormFields({
    initialStudent,
    loading = false,
    onSubmit,
    onCancel,
}: StudentFormProps) {

    const [
        form,
        setForm,
    ] = useState<StudentFormState>(
        () =>
            createInitialFormState(
                initialStudent,
            ),
    );

    const [
        formError,
        setFormError,
    ] = useState("");

    // ========================================================
    // Update Field
    // ========================================================

    function updateField<
        K extends keyof StudentFormState,
    >(
        field: K,
        value: StudentFormState[K],
    ) {
        setForm((current) => ({
            ...current,
            [field]: value,
        }));
    }

    // ========================================================
    // Submit Form
    // ========================================================

    const handleSubmit = async (
        event: SyntheticEvent<HTMLFormElement>,
    ) => {
        event.preventDefault();

        setFormError("");

        // ----------------------------------------------------
        // Required Field Validation
        // ----------------------------------------------------

        if (!form.admissionNumber.trim()) {
            setFormError(
                "Admission number is required.",
            );

            return;
        }

        if (!form.firstName.trim()) {
            setFormError(
                "First name is required.",
            );

            return;
        }

        if (!form.lastName.trim()) {
            setFormError(
                "Last name is required.",
            );

            return;
        }

        if (!form.gender) {
            setFormError(
                "Gender is required.",
            );

            return;
        }

        if (!form.dateOfBirth) {
            setFormError(
                "Date of birth is required.",
            );

            return;
        }

        if (!form.admissionDate) {
            setFormError(
                "Admission date is required.",
            );

            return;
        }

        // ----------------------------------------------------
        // Date Validation
        // ----------------------------------------------------

        if (
            new Date(form.admissionDate) <
            new Date(form.dateOfBirth)
        ) {
            setFormError(
                "Admission date cannot be earlier than date of birth.",
            );

            return;
        }

        // ----------------------------------------------------
        // Build FormData
        // ----------------------------------------------------

        const formData = new FormData();

        formData.append(
            "admission_number",
            form.admissionNumber.trim(),
        );

        formData.append(
            "first_name",
            form.firstName.trim(),
        );

        formData.append(
            "middle_name",
            form.middleName.trim(),
        );

        formData.append(
            "last_name",
            form.lastName.trim(),
        );

        formData.append(
            "gender",
            form.gender,
        );

        formData.append(
            "date_of_birth",
            form.dateOfBirth,
        );

        formData.append(
            "place_of_birth",
            form.placeOfBirth.trim(),
        );

        formData.append(
            "nationality",
            form.nationality.trim(),
        );

        formData.append(
            "religion",
            form.religion.trim(),
        );

        formData.append(
            "blood_group",
            form.bloodGroup,
        );

        formData.append(
            "email",
            form.email.trim(),
        );

        formData.append(
            "phone_number",
            form.phoneNumber.trim(),
        );

        formData.append(
            "address",
            form.address.trim(),
        );

        formData.append(
            "city",
            form.city.trim(),
        );

        formData.append(
            "state",
            form.state.trim(),
        );

        formData.append(
            "country",
            form.country.trim(),
        );

        formData.append(
            "admission_date",
            form.admissionDate,
        );

        formData.append(
            "current_status",
            form.currentStatus,
        );

        // ----------------------------------------------------
        // Student Photo
        // ----------------------------------------------------

        if (form.photo) {
            formData.append(
                "photo",
                form.photo,
            );
        }

        // ----------------------------------------------------
        // Submit
        // ----------------------------------------------------

        try {
            await onSubmit(formData);
        } catch {
            setFormError(
                "Unable to save student. Please check the form and try again.",
            );
        }
    };

    // ========================================================
    // Render
    // ========================================================

    return (
        <form
            className="student-form"
            onSubmit={handleSubmit}
        >

            {/* ==================================================
                Error Message
            ================================================== */}

            {formError && (
                <div
                    className="alert alert-error"
                    role="alert"
                >
                    {formError}
                </div>
            )}

            {/* ==================================================
                Personal Information
            ================================================== */}

            <section className="form-section">

                <h2>
                    Personal Information
                </h2>

                <div className="form-grid">

                    {/* Admission Number */}

                    <div className="form-group">

                        <label htmlFor="admission-number">
                            Admission Number *
                        </label>

                        <input
                            id="admission-number"
                            type="text"
                            value={
                                form.admissionNumber
                            }
                            onChange={(event) =>
                                updateField(
                                    "admissionNumber",
                                    event.target.value,
                                )
                            }
                            required
                            disabled={loading}
                        />

                    </div>

                    {/* First Name */}

                    <div className="form-group">

                        <label htmlFor="first-name">
                            First Name *
                        </label>

                        <input
                            id="first-name"
                            type="text"
                            value={
                                form.firstName
                            }
                            onChange={(event) =>
                                updateField(
                                    "firstName",
                                    event.target.value,
                                )
                            }
                            required
                            disabled={loading}
                        />

                    </div>

                    {/* Middle Name */}

                    <div className="form-group">

                        <label htmlFor="middle-name">
                            Middle Name
                        </label>

                        <input
                            id="middle-name"
                            type="text"
                            value={
                                form.middleName
                            }
                            onChange={(event) =>
                                updateField(
                                    "middleName",
                                    event.target.value,
                                )
                            }
                            disabled={loading}
                        />

                    </div>

                    {/* Last Name */}

                    <div className="form-group">

                        <label htmlFor="last-name">
                            Last Name *
                        </label>

                        <input
                            id="last-name"
                            type="text"
                            value={
                                form.lastName
                            }
                            onChange={(event) =>
                                updateField(
                                    "lastName",
                                    event.target.value,
                                )
                            }
                            required
                            disabled={loading}
                        />

                    </div>

                    {/* Gender */}

                    <div className="form-group">

                        <label htmlFor="gender">
                            Gender *
                        </label>

                        <select
                            id="gender"
                            value={
                                form.gender
                            }
                            onChange={(event) =>
                                updateField(
                                    "gender",
                                    event.target
                                        .value as
                                        | Gender
                                        | "",
                                )
                            }
                            required
                            disabled={loading}
                        >
                            <option value="">
                                Select Gender
                            </option>

                            <option value="Male">
                                Male
                            </option>

                            <option value="Female">
                                Female
                            </option>

                        </select>

                    </div>

                    {/* Date of Birth */}

                    <div className="form-group">

                        <label htmlFor="date-of-birth">
                            Date of Birth *
                        </label>

                        <input
                            id="date-of-birth"
                            type="date"
                            value={
                                form.dateOfBirth
                            }
                            onChange={(event) =>
                                updateField(
                                    "dateOfBirth",
                                    event.target.value,
                                )
                            }
                            required
                            disabled={loading}
                        />

                    </div>

                    {/* Place of Birth */}

                    <div className="form-group">

                        <label htmlFor="place-of-birth">
                            Place of Birth
                        </label>

                        <input
                            id="place-of-birth"
                            type="text"
                            value={
                                form.placeOfBirth
                            }
                            onChange={(event) =>
                                updateField(
                                    "placeOfBirth",
                                    event.target.value,
                                )
                            }
                            disabled={loading}
                        />

                    </div>

                    {/* Nationality */}

                    <div className="form-group">

                        <label htmlFor="nationality">
                            Nationality
                        </label>

                        <input
                            id="nationality"
                            type="text"
                            value={
                                form.nationality
                            }
                            onChange={(event) =>
                                updateField(
                                    "nationality",
                                    event.target.value,
                                )
                            }
                            disabled={loading}
                        />

                    </div>

                    {/* Religion */}

                    <div className="form-group">

                        <label htmlFor="religion">
                            Religion
                        </label>

                        <input
                            id="religion"
                            type="text"
                            value={
                                form.religion
                            }
                            onChange={(event) =>
                                updateField(
                                    "religion",
                                    event.target.value,
                                )
                            }
                            disabled={loading}
                        />

                    </div>

                    {/* Blood Group */}

                    <div className="form-group">

                        <label htmlFor="blood-group">
                            Blood Group
                        </label>

                        <select
                            id="blood-group"
                            value={
                                form.bloodGroup
                            }
                            onChange={(event) =>
                                updateField(
                                    "bloodGroup",
                                    event.target
                                        .value as
                                        | BloodGroup
                                        | "",
                                )
                            }
                            disabled={loading}
                        >
                            <option value="">
                                Select Blood Group
                            </option>

                            <option value="A+">
                                A+
                            </option>

                            <option value="A-">
                                A-
                            </option>

                            <option value="B+">
                                B+
                            </option>

                            <option value="B-">
                                B-
                            </option>

                            <option value="AB+">
                                AB+
                            </option>

                            <option value="AB-">
                                AB-
                            </option>

                            <option value="O+">
                                O+
                            </option>

                            <option value="O-">
                                O-
                            </option>
                        </select>

                    </div>

                </div>

            </section>

            {/* ==================================================
                Contact Information
            ================================================== */}

            <section className="form-section">

                <h2>
                    Contact Information
                </h2>

                <div className="form-grid">

                    {/* Email */}

                    <div className="form-group">

                        <label htmlFor="email">
                            Email
                        </label>

                        <input
                            id="email"
                            type="email"
                            value={
                                form.email
                            }
                            onChange={(event) =>
                                updateField(
                                    "email",
                                    event.target.value,
                                )
                            }
                            disabled={loading}
                        />

                    </div>

                    {/* Phone Number */}

                    <div className="form-group">

                        <label htmlFor="phone-number">
                            Phone Number
                        </label>

                        <input
                            id="phone-number"
                            type="tel"
                            value={
                                form.phoneNumber
                            }
                            onChange={(event) =>
                                updateField(
                                    "phoneNumber",
                                    event.target.value,
                                )
                            }
                            disabled={loading}
                        />

                    </div>

                    {/* Address */}

                    <div className="form-group form-group-full">

                        <label htmlFor="address">
                            Address
                        </label>

                        <textarea
                            id="address"
                            value={
                                form.address
                            }
                            onChange={(event) =>
                                updateField(
                                    "address",
                                    event.target.value,
                                )
                            }
                            rows={3}
                            disabled={loading}
                        />

                    </div>

                    {/* City */}

                    <div className="form-group">

                        <label htmlFor="city">
                            City
                        </label>

                        <input
                            id="city"
                            type="text"
                            value={
                                form.city
                            }
                            onChange={(event) =>
                                updateField(
                                    "city",
                                    event.target.value,
                                )
                            }
                            disabled={loading}
                        />

                    </div>

                    {/* State */}

                    <div className="form-group">

                        <label htmlFor="state">
                            State
                        </label>

                        <input
                            id="state"
                            type="text"
                            value={
                                form.state
                            }
                            onChange={(event) =>
                                updateField(
                                    "state",
                                    event.target.value,
                                )
                            }
                            disabled={loading}
                        />

                    </div>

                    {/* Country */}

                    <div className="form-group">

                        <label htmlFor="country">
                            Country
                        </label>

                        <input
                            id="country"
                            type="text"
                            value={
                                form.country
                            }
                            onChange={(event) =>
                                updateField(
                                    "country",
                                    event.target.value,
                                )
                            }
                            disabled={loading}
                        />

                    </div>

                </div>

            </section>

            {/* ==================================================
                Admission Information
            ================================================== */}

            <section className="form-section">

                <h2>
                    Admission Information
                </h2>

                <div className="form-grid">

                    {/* Admission Date */}

                    <div className="form-group">

                        <label htmlFor="admission-date">
                            Admission Date *
                        </label>

                        <input
                            id="admission-date"
                            type="date"
                            value={
                                form.admissionDate
                            }
                            onChange={(event) =>
                                updateField(
                                    "admissionDate",
                                    event.target.value,
                                )
                            }
                            required
                            disabled={loading}
                        />

                    </div>

                    {/* Status */}

                    <div className="form-group">

                        <label htmlFor="current-status">
                            Status
                        </label>

                        <select
                            id="current-status"
                            value={
                                form.currentStatus
                            }
                            onChange={(event) =>
                                updateField(
                                    "currentStatus",
                                    event.target
                                        .value as Student["current_status"],
                                )
                            }
                            disabled={loading}
                        >
                            <option value="Registered">
                                Registered
                            </option>

                            <option value="Active">
                                Active
                            </option>

                            <option value="Suspended">
                                Suspended
                            </option>

                            <option value="Transferred">
                                Transferred
                            </option>

                            <option value="Withdrawn">
                                Withdrawn
                            </option>

                            <option value="Graduated">
                                Graduated
                            </option>

                            <option value="Alumni">
                                Alumni
                            </option>
                        </select>

                    </div>

                    {/* Student Photo */}

                    <div className="form-group">

                        <label htmlFor="student-photo">
                            Student Photo
                        </label>

                        <input
                            id="student-photo"
                            type="file"
                            accept="image/*"
                            onChange={(event) => {
                                const file =
                                    event.target.files?.[0] ??
                                    null;

                                updateField(
                                    "photo",
                                    file,
                                );
                            }}
                            disabled={loading}
                        />

                    </div>

                </div>

            </section>

            {/* ==================================================
                Form Actions
            ================================================== */}

            <div className="form-actions">

                <button
                    type="button"
                    className="btn btn-secondary"
                    onClick={onCancel}
                    disabled={loading}
                >
                    Cancel
                </button>

                <button
                    type="submit"
                    className="btn btn-primary"
                    disabled={loading}
                >
                    {loading
                        ? "Saving..."
                        : initialStudent
                          ? "Update Student"
                          : "Save Student"}
                </button>

            </div>

        </form>
    );
}

export default StudentForm;