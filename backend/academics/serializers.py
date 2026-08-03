from rest_framework import serializers

from .models import (
    Department,
    AcademicYear,
    Term,
    Classroom,
    SchoolClass,
    Section,
    SubjectCategory,
    Subject,
)


# ==========================================================
# Department
# ==========================================================

class DepartmentSerializer(serializers.ModelSerializer):

    class Meta:
        model = Department
        fields = "__all__"


# ==========================================================
# Academic Year
# ==========================================================

class AcademicYearSerializer(serializers.ModelSerializer):

    class Meta:
        model = AcademicYear
        fields = "__all__"

    def validate(self, attrs):
        start = attrs.get("start_date")
        end = attrs.get("end_date")

        if start and end and end <= start:
            raise serializers.ValidationError(
                "End date must be later than the start date."
            )

        return attrs


# ==========================================================
# Term
# ==========================================================

class TermSerializer(serializers.ModelSerializer):

    academic_year_name = serializers.ReadOnlyField(
        source="academic_year.year_name"
    )

    class Meta:
        model = Term
        fields = "__all__"

    def validate(self, attrs):
        start = attrs.get("start_date")
        end = attrs.get("end_date")

        if start and end and end <= start:
            raise serializers.ValidationError(
                "End date must be later than the start date."
            )

        return attrs


# ==========================================================
# Classroom
# ==========================================================

class ClassroomSerializer(serializers.ModelSerializer):

    class Meta:
        model = Classroom
        fields = "__all__"

    def validate_capacity(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Capacity must be greater than zero."
            )

        return value


# ==========================================================
# School Class
# ==========================================================

class SchoolClassListSerializer(serializers.ModelSerializer):

    department_name = serializers.ReadOnlyField(
        source="department.department_name"
    )

    class Meta:
        model = SchoolClass
        fields = (
            "class_id",
            "class_name",
            "class_code",
            "department_name",
        )


class SchoolClassSerializer(serializers.ModelSerializer):

    department_name = serializers.ReadOnlyField(
        source="department.department_name"
    )

    class Meta:
        model = SchoolClass
        fields = "__all__"


# ==========================================================
# Section
# ==========================================================

class SectionSerializer(serializers.ModelSerializer):

    class_name = serializers.ReadOnlyField(
        source="school_class.class_name"
    )

    classroom_name = serializers.ReadOnlyField(
        source="classroom.room_number"
    )

    class Meta:
        model = Section
        fields = "__all__"

    def validate_capacity(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Capacity must be greater than zero."
            )

        return value


# ==========================================================
# Subject Category
# ==========================================================

class SubjectCategorySerializer(serializers.ModelSerializer):

    class Meta:
        model = SubjectCategory
        fields = "__all__"


# ==========================================================
# Subject
# ==========================================================

class SubjectListSerializer(serializers.ModelSerializer):

    department_name = serializers.ReadOnlyField(
        source="department.department_name"
    )

    category_name = serializers.ReadOnlyField(
        source="category.category_name"
    )

    class Meta:
        model = Subject
        fields = (
            "subject_id",
            "subject_name",
            "subject_code",
            "department_name",
            "category_name",
        )


class SubjectSerializer(serializers.ModelSerializer):

    department_name = serializers.ReadOnlyField(
        source="department.department_name"
    )

    category_name = serializers.ReadOnlyField(
        source="category.category_name"
    )

    class Meta:
        model = Subject
        fields = "__all__"

    def validate_subject_code(self, value):
        subject = self.instance

        queryset = Subject.objects.filter(subject_code=value)

        if subject:
            queryset = queryset.exclude(pk=subject.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "Subject code already exists."
            )

        return value


from datetime import date

from .models import (
    TeacherSubjectAssignment,
    ClassTeacherAssignment,
    StudentEnrollment,
    StudentPromotion,
    Timetable,
)


# ==========================================================
# Teacher Subject Assignment
# ==========================================================

class TeacherSubjectAssignmentSerializer(serializers.ModelSerializer):

    teacher_name = serializers.ReadOnlyField(
        source="teacher.__str__"
    )

    subject_name = serializers.ReadOnlyField(
        source="subject.subject_name"
    )

    class_name = serializers.ReadOnlyField(
        source="school_class.class_name"
    )

    section_name = serializers.ReadOnlyField(
        source="section.section_name"
    )

    class Meta:
        model = TeacherSubjectAssignment
        fields = "__all__"

    def validate(self, attrs):

        teacher = attrs["teacher"]
        subject = attrs["subject"]
        school_class = attrs["school_class"]
        section = attrs["section"]
        academic_year = attrs["academic_year"]
        term = attrs["term"]

        queryset = TeacherSubjectAssignment.objects.filter(
            teacher=teacher,
            subject=subject,
            school_class=school_class,
            section=section,
            academic_year=academic_year,
            term=term,
        )

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "This teacher is already assigned to this subject."
            )

        return attrs


# ==========================================================
# Class Teacher Assignment
# ==========================================================

class ClassTeacherAssignmentSerializer(serializers.ModelSerializer):

    teacher_name = serializers.ReadOnlyField(
        source="teacher.__str__"
    )

    class_name = serializers.ReadOnlyField(
        source="school_class.class_name"
    )

    section_name = serializers.ReadOnlyField(
        source="section.section_name"
    )

    class Meta:
        model = ClassTeacherAssignment
        fields = "__all__"

    def validate(self, attrs):

        queryset = ClassTeacherAssignment.objects.filter(
            school_class=attrs["school_class"],
            section=attrs["section"],
            academic_year=attrs["academic_year"],
            term=attrs["term"],
        )

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "A class teacher has already been assigned."
            )

        return attrs


# ==========================================================
# Student Enrollment
# ==========================================================

class StudentEnrollmentSerializer(serializers.ModelSerializer):

    student_name = serializers.ReadOnlyField(
        source="student.__str__"
    )

    class_name = serializers.ReadOnlyField(
        source="school_class.class_name"
    )

    section_name = serializers.ReadOnlyField(
        source="section.section_name"
    )

    academic_year_name = serializers.ReadOnlyField(
        source="academic_year.year_name"
    )

    class Meta:
        model = StudentEnrollment
        fields = "__all__"

    def validate(self, attrs):

        queryset = StudentEnrollment.objects.filter(
            student=attrs["student"],
            academic_year=attrs["academic_year"],
        )

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "Student is already enrolled for this academic year."
            )

        return attrs


# ==========================================================
# Student Promotion
# ==========================================================

class StudentPromotionSerializer(serializers.ModelSerializer):

    student_name = serializers.ReadOnlyField(
        source="student.__str__"
    )

    from_class_name = serializers.ReadOnlyField(
        source="from_class.class_name"
    )

    to_class_name = serializers.ReadOnlyField(
        source="to_class.class_name"
    )

    promoted_by_name = serializers.ReadOnlyField(
        source="promoted_by.__str__"
    )

    class Meta:
        model = StudentPromotion
        fields = "__all__"

    def validate(self, attrs):

        if attrs["from_class"] == attrs["to_class"]:
            raise serializers.ValidationError(
                "Promotion class cannot be the same."
            )

        if attrs["promoted_date"] > date.today():
            raise serializers.ValidationError(
                "Promotion date cannot be in the future."
            )

        return attrs


# ==========================================================
# Timetable
# ==========================================================

class TimetableSerializer(serializers.ModelSerializer):

    teacher_name = serializers.ReadOnlyField(
        source="teacher.__str__"
    )

    subject_name = serializers.ReadOnlyField(
        source="subject.subject_name"
    )

    class_name = serializers.ReadOnlyField(
        source="school_class.class_name"
    )

    section_name = serializers.ReadOnlyField(
        source="section.section_name"
    )

    classroom_name = serializers.ReadOnlyField(
        source="classroom.room_number"
    )

    class Meta:
        model = Timetable
        fields = "__all__"

    def validate(self, attrs):

        start = attrs["start_time"]
        end = attrs["end_time"]

        if end <= start:
            raise serializers.ValidationError(
                "End time must be after start time."
            )

        queryset = Timetable.objects.filter(
            weekday=attrs["weekday"],
            teacher=attrs["teacher"],
            academic_year=attrs["academic_year"],
            term=attrs["term"],
            start_time__lt=end,
            end_time__gt=start,
        )

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "Teacher already has another class during this period."
            )

        return attrs