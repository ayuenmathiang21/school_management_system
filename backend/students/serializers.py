from rest_framework import serializers

from .models import (
    Student,
    Parent,
    StudentParent,
    StudentMedicalRecord,
    StudentDocument,
    EmergencyContact,
    StudentStatusHistory,
)


# ---------------------------------------------------
# Parent Serializer
# ---------------------------------------------------
class ParentSerializer(serializers.ModelSerializer):
    class Meta:
        model = Parent
        fields = "__all__"


# ---------------------------------------------------
# Student-Parent Relationship Serializer
# ---------------------------------------------------
class StudentParentSerializer(serializers.ModelSerializer):
    parent = ParentSerializer(read_only=True)

    parent_id = serializers.PrimaryKeyRelatedField(
        queryset=Parent.objects.all(),
        source="parent",
        write_only=True
    )

    student_id = serializers.PrimaryKeyRelatedField(
        queryset=Student.objects.all(),
        source="student",
        write_only=True
    )

    class Meta:
        model = StudentParent
        fields = [
            "id",
            "student",
            "student_id",
            "parent",
            "parent_id",
            "relationship",
            "is_primary",
            "lives_with_student",
        ]
        read_only_fields = ["student"]


# ---------------------------------------------------
# Medical Record Serializer
# ---------------------------------------------------
class StudentMedicalRecordSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentMedicalRecord
        fields = "__all__"


# ---------------------------------------------------
# Student Document Serializer
# ---------------------------------------------------
class StudentDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = StudentDocument
        fields = "__all__"


# ---------------------------------------------------
# Emergency Contact Serializer
# ---------------------------------------------------
class EmergencyContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = EmergencyContact
        fields = "__all__"


# ---------------------------------------------------
# Student Status History Serializer
# ---------------------------------------------------
class StudentStatusHistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.SerializerMethodField()

    class Meta:
        model = StudentStatusHistory
        fields = "__all__"

    def get_changed_by_name(self, obj):
        if obj.changed_by:
            return obj.changed_by.get_username()
        return None


# ---------------------------------------------------
# Student List Serializer
# Used for list endpoint
# ---------------------------------------------------
class StudentListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Student
        fields = [
            "student_id",
            "admission_number",
            "first_name",
            "middle_name",
            "last_name",
            "gender",
            "phone_number",
             "email",
            "current_status",
            "admission_date",
             "photo",
        ]


# ---------------------------------------------------
# Student Detail Serializer
# Used for retrieve endpoint
# ---------------------------------------------------
class StudentDetailSerializer(serializers.ModelSerializer):

    parents = ParentSerializer(many=True, read_only=True)

    medical_record = StudentMedicalRecordSerializer(
        read_only=True
    )

    documents = StudentDocumentSerializer(
        many=True,
        read_only=True
    )

    emergency_contacts = EmergencyContactSerializer(
        many=True,
        read_only=True
    )

    status_history = StudentStatusHistorySerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Student
        fields = "__all__"


# ---------------------------------------------------
# Student Create/Update Serializer
# ---------------------------------------------------
class StudentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Student
        fields = "__all__"

    def validate(self, attrs):
        dob = attrs.get("date_of_birth")
        admission_date = attrs.get("admission_date")

        if dob and admission_date:
            if admission_date < dob:
                raise serializers.ValidationError(
                    {
                        "admission_date":
                        "Admission date cannot be earlier than date of birth."
                    }
                )

        return attrs