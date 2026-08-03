from rest_framework import serializers

from .models import (
    Teacher,
    TeacherQualification,
    TeacherExperience,
    TeacherDocument,
    TeacherEmergencyContact,
    TeacherStatusHistory,
)


# ==========================================================
# Teacher Qualification Serializer
# ==========================================================

class TeacherQualificationSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeacherQualification
        fields = "__all__"


# ==========================================================
# Teacher Experience Serializer
# ==========================================================

class TeacherExperienceSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeacherExperience
        fields = "__all__"


# ==========================================================
# Teacher Document Serializer
# ==========================================================

class TeacherDocumentSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeacherDocument
        fields = "__all__"


# ==========================================================
# Teacher Emergency Contact Serializer
# ==========================================================

class TeacherEmergencyContactSerializer(serializers.ModelSerializer):
    class Meta:
        model = TeacherEmergencyContact
        fields = "__all__"


# ==========================================================
# Teacher Status History Serializer
# ==========================================================

class TeacherStatusHistorySerializer(serializers.ModelSerializer):
    changed_by_name = serializers.SerializerMethodField()

    class Meta:
        model = TeacherStatusHistory
        fields = "__all__"

    def get_changed_by_name(self, obj):
        if obj.changed_by:
            return obj.changed_by.get_username()
        return None


# ==========================================================
# Teacher List Serializer
# Used for GET /teachers/
# ==========================================================

class TeacherListSerializer(serializers.ModelSerializer):

    class Meta:
        model = Teacher
        fields = [
            "teacher_id",
            "employee_number",
            "first_name",
            "middle_name",
            "last_name",
            "designation",
            "department",
            "employment_type",
            "status",
        ]


# ==========================================================
# Teacher Detail Serializer
# Used for GET /teachers/{id}/
# ==========================================================

class TeacherDetailSerializer(serializers.ModelSerializer):

    qualifications = TeacherQualificationSerializer(
        many=True,
        read_only=True
    )

    experiences = TeacherExperienceSerializer(
        many=True,
        read_only=True
    )

    documents = TeacherDocumentSerializer(
        many=True,
        read_only=True
    )

    emergency_contacts = TeacherEmergencyContactSerializer(
        many=True,
        read_only=True
    )

    status_history = TeacherStatusHistorySerializer(
        many=True,
        read_only=True
    )

    class Meta:
        model = Teacher
        fields = "__all__"


# ==========================================================
# Teacher Create / Update Serializer
# ==========================================================

class TeacherSerializer(serializers.ModelSerializer):

    class Meta:
        model = Teacher
        fields = "__all__"

    def validate(self, attrs):
        employment_date = attrs.get("employment_date")
        date_of_birth = attrs.get("date_of_birth")

        if employment_date and date_of_birth:
            if employment_date < date_of_birth:
                raise serializers.ValidationError(
                    {
                        "employment_date":
                        "Employment date cannot be earlier than the date of birth."
                    }
                )

        return attrs

    def validate_salary(self, value):
        if value < 0:
            raise serializers.ValidationError(
                "Salary cannot be negative."
            )
        return value

    def validate_email(self, value):
        teacher = self.instance

        queryset = Teacher.objects.filter(email=value)

        if teacher:
            queryset = queryset.exclude(pk=teacher.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "A teacher with this email already exists."
            )

        return value

    def validate_employee_number(self, value):
        teacher = self.instance

        queryset = Teacher.objects.filter(employee_number=value)

        if teacher:
            queryset = queryset.exclude(pk=teacher.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "Employee number already exists."
            )

        return value