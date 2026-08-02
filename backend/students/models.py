import uuid

from django.conf import settings
from django.db import models


class Student(models.Model):
    class Gender(models.TextChoices):
        MALE = "Male", "Male"
        FEMALE = "Female", "Female"

    class Status(models.TextChoices):
        REGISTERED = "Registered", "Registered"
        ACTIVE = "Active", "Active"
        SUSPENDED = "Suspended", "Suspended"
        TRANSFERRED = "Transferred", "Transferred"
        WITHDRAWN = "Withdrawn", "Withdrawn"
        GRADUATED = "Graduated", "Graduated"
        ALUMNI = "Alumni", "Alumni"

    class BloodGroup(models.TextChoices):
        A_POS = "A+", "A+"
        A_NEG = "A-", "A-"
        B_POS = "B+", "B+"
        B_NEG = "B-", "B-"
        AB_POS = "AB+", "AB+"
        AB_NEG = "AB-", "AB-"
        O_POS = "O+", "O+"
        O_NEG = "O-", "O-"

    student_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    admission_number = models.CharField(
        max_length=30,
        unique=True
    )

    first_name = models.CharField(max_length=100)
    middle_name = models.CharField(
        max_length=100,
        blank=True
    )
    last_name = models.CharField(max_length=100)

    gender = models.CharField(
        max_length=10,
        choices=Gender.choices
    )

    date_of_birth = models.DateField()
    place_of_birth = models.CharField(
        max_length=100,
        blank=True
    )

    nationality = models.CharField(
        max_length=100,
        blank=True
    )

    religion = models.CharField(
        max_length=100,
        blank=True
    )

    blood_group = models.CharField(
        max_length=3,
        choices=BloodGroup.choices,
        blank=True
    )

    email = models.EmailField(
        blank=True,
        null=True
    )

    phone_number = models.CharField(
        max_length=20,
        blank=True
    )

    address = models.TextField(blank=True)
    city = models.CharField(max_length=100, blank=True)
    state = models.CharField(max_length=100, blank=True)
    country = models.CharField(max_length=100, blank=True)

    admission_date = models.DateField()

    current_status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.REGISTERED
    )

    photo = models.ImageField(
        upload_to="students/photos/",
        blank=True,
        null=True
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    class Meta:
        ordering = ["admission_number"]

    def __str__(self):
        return f"{self.admission_number} - {self.first_name} {self.last_name}"


class Parent(models.Model):
    class Gender(models.TextChoices):
        MALE = "Male", "Male"
        FEMALE = "Female", "Female"

    class Relationship(models.TextChoices):
        FATHER = "Father", "Father"
        MOTHER = "Mother", "Mother"
        GUARDIAN = "Guardian", "Guardian"

    parent_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    first_name = models.CharField(max_length=100)
    last_name = models.CharField(max_length=100)

    gender = models.CharField(
        max_length=10,
        choices=Gender.choices
    )

    relationship = models.CharField(
        max_length=20,
        choices=Relationship.choices
    )

    phone_number = models.CharField(max_length=20)

    alternative_phone = models.CharField(
        max_length=20,
        blank=True
    )

    email = models.EmailField(
        blank=True,
        null=True
    )

    occupation = models.CharField(
        max_length=100,
        blank=True
    )

    employer = models.CharField(
        max_length=100,
        blank=True
    )

    national_id = models.CharField(
        max_length=50,
        blank=True
    )

    address = models.TextField(blank=True)

    emergency_contact = models.BooleanField(
        default=False
    )

    created_at = models.DateTimeField(
        auto_now_add=True
    )

    updated_at = models.DateTimeField(
        auto_now=True
    )

    students = models.ManyToManyField(
        Student,
        through="StudentParent",
        related_name="parents"
    )

    def __str__(self):
        return f"{self.first_name} {self.last_name}"


class StudentParent(models.Model):
    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE
    )

    parent = models.ForeignKey(
        Parent,
        on_delete=models.CASCADE
    )

    relationship = models.CharField(
        max_length=20,
        choices=Parent.Relationship.choices
    )

    is_primary = models.BooleanField(
        default=False
    )

    lives_with_student = models.BooleanField(
        default=True
    )

    class Meta:
        unique_together = ("student", "parent")

    def __str__(self):
        return f"{self.student} - {self.parent}"


class StudentMedicalRecord(models.Model):
    student = models.OneToOneField(
        Student,
        on_delete=models.CASCADE,
        related_name="medical_record"
    )

    blood_group = models.CharField(
        max_length=3,
        choices=Student.BloodGroup.choices,
        blank=True
    )

    allergies = models.TextField(blank=True)

    chronic_conditions = models.TextField(
        blank=True
    )

    disabilities = models.TextField(blank=True)

    medications = models.TextField(blank=True)

    doctor_name = models.CharField(
        max_length=100,
        blank=True
    )

    doctor_phone = models.CharField(
        max_length=20,
        blank=True
    )

    emergency_notes = models.TextField(
        blank=True
    )

    def __str__(self):
        return f"Medical Record - {self.student}"


class StudentDocument(models.Model):
    class DocumentType(models.TextChoices):
        BIRTH_CERTIFICATE = "Birth Certificate", "Birth Certificate"
        NATIONAL_ID = "National ID", "National ID"
        PASSPORT = "Passport", "Passport"
        REPORT_CARD = "Report Card", "Report Card"
        TRANSFER_CERTIFICATE = "Transfer Certificate", "Transfer Certificate"
        MEDICAL_REPORT = "Medical Report", "Medical Report"
        PHOTO = "Passport Photo", "Passport Photo"
        OTHER = "Other", "Other"

    document_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="documents"
    )

    document_name = models.CharField(
        max_length=200
    )

    document_type = models.CharField(
        max_length=50,
        choices=DocumentType.choices
    )

    document_file = models.FileField(
        upload_to="students/documents/"
    )

    issue_date = models.DateField(
        blank=True,
        null=True
    )

    expiry_date = models.DateField(
        blank=True,
        null=True
    )

    uploaded_at = models.DateTimeField(
        auto_now_add=True
    )

    def __str__(self):
        return self.document_name


class EmergencyContact(models.Model):
    contact_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="emergency_contacts"
    )

    full_name = models.CharField(
        max_length=150
    )

    relationship = models.CharField(
        max_length=50
    )

    phone_number = models.CharField(
        max_length=20
    )

    email = models.EmailField(
        blank=True,
        null=True
    )

    address = models.TextField(
        blank=True
    )

    def __str__(self):
        return self.full_name


class StudentStatusHistory(models.Model):
    history_id = models.UUIDField(
        primary_key=True,
        default=uuid.uuid4,
        editable=False
    )

    student = models.ForeignKey(
        Student,
        on_delete=models.CASCADE,
        related_name="status_history"
    )

    status = models.CharField(
        max_length=20,
        choices=Student.Status.choices
    )

    reason = models.TextField(
        blank=True
    )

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
        return f"{self.student} - {self.status}"