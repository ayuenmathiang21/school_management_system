import uuid

from django.conf import settings
from django.db import models


class Teacher(models.Model):
    class Gender(models.TextChoices):
        MALE = "Male", "Male"
        FEMALE = "Female", "Female"

    class EmploymentType(models.TextChoices):
        FULL_TIME = "Full Time", "Full Time"
        PART_TIME = "Part Time", "Part Time"
        CONTRACT = "Contract", "Contract"

    class Status(models.TextChoices):
        RECRUITED = "Recruited", "Recruited"
        ACTIVE = "Active", "Active"
        ON_LEAVE = "On Leave", "On Leave"
        SUSPENDED = "Suspended", "Suspended"
        RESIGNED = "Resigned", "Resigned"
        RETIRED = "Retired", "Retired"
        TERMINATED = "Terminated", "Terminated"

    teacher_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    employee_number = models.CharField(
        max_length=30,
        unique=True
    )

    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(max_length=100, blank=True)
    last_name = models.CharField(max_length=100)

    gender = models.CharField(
        max_length=10,
        choices=Gender.choices
    )

    date_of_birth = models.DateField()

    nationality = models.CharField(
        max_length=100,
        blank=True
    )

    national_id = models.CharField(
        max_length=50,
        blank=True
    )

    phone_number = models.CharField(max_length=20)

    alternative_phone = models.CharField(
        max_length=20,
        blank=True
    )

    email = models.EmailField(
        unique=True
    )

    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)

    photo = models.ImageField(
        upload_to="teachers/photos/",
        blank=True,
        null=True
    )

    employment_date = models.DateField()

    employment_type = models.CharField(
        max_length=20,
        choices=EmploymentType.choices
    )

    designation = models.CharField(max_length=100)

    # Replace with ForeignKey when Department module is created
    department = models.CharField(max_length=100)

    salary = models.DecimalField(
        max_digits=12,
        decimal_places=2,
        default=0
    )

    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.RECRUITED
    )

    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        ordering = ["employee_number"]

    def __str__(self):
        return f"{self.employee_number} - {self.first_name} {self.last_name}"


class TeacherQualification(models.Model):
    qualification_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name="qualifications"
    )

    qualification = models.CharField(max_length=150)

    institution = models.CharField(max_length=200)

    specialization = models.CharField(
        max_length=150,
        blank=True
    )

    graduation_year = models.PositiveIntegerField()

    certificate_file = models.FileField(
        upload_to="teachers/qualifications/",
        blank=True,
        null=True
    )

    def __str__(self):
        return f"{self.teacher} - {self.qualification}"


class TeacherExperience(models.Model):
    experience_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name="experiences"
    )

    employer = models.CharField(max_length=200)

    position = models.CharField(max_length=150)

    start_date = models.DateField()

    end_date = models.DateField(
        blank=True,
        null=True
    )

    responsibilities = models.TextField(blank=True)

    def __str__(self):
        return f"{self.teacher} - {self.position}"


class TeacherDocument(models.Model):
    class DocumentType(models.TextChoices):
        CONTRACT = "Employment Contract", "Employment Contract"
        DEGREE = "Degree Certificate", "Degree Certificate"
        TRANSCRIPT = "Academic Transcript", "Academic Transcript"
        LICENSE = "Teaching License", "Teaching License"
        CV = "Curriculum Vitae", "Curriculum Vitae"
        PASSPORT = "Passport", "Passport"
        NATIONAL_ID = "National ID", "National ID"
        POLICE_CLEARANCE = "Police Clearance", "Police Clearance"
        OTHER = "Other", "Other"

    document_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name="documents"
    )

    document_name = models.CharField(max_length=200)

    document_type = models.CharField(
        max_length=50,
        choices=DocumentType.choices
    )

    file = models.FileField(
        upload_to="teachers/documents/"
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.document_name


class TeacherEmergencyContact(models.Model):
    contact_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name="emergency_contacts"
    )

    full_name = models.CharField(max_length=150)

    relationship = models.CharField(max_length=100)

    phone_number = models.CharField(max_length=20)

    email = models.EmailField(
        blank=True,
        null=True
    )

    address = models.TextField(blank=True)

    def __str__(self):
        return self.full_name


class TeacherStatusHistory(models.Model):
    history_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    teacher = models.ForeignKey(
        Teacher,
        on_delete=models.CASCADE,
        related_name="status_history"
    )

    status = models.CharField(
        max_length=20,
        choices=Teacher.Status.choices
    )

    reason = models.TextField(blank=True)

    effective_date = models.DateField()

    changed_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.SET_NULL,
        null=True,
        blank=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    class Meta:
        ordering = ["-effective_date"]

    def __str__(self):
        return f"{self.teacher} - {self.status}"