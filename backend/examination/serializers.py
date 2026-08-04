from rest_framework import serializers

from .models import (
    ExamType,
    Exam,
    ExamSchedule,
    GradeScale,
    StudentMark,
    ReportCard,
    ResultPublication,
)


# ==========================================================
# Exam Type Serializer
# ==========================================================

class ExamTypeSerializer(serializers.ModelSerializer):

    class Meta:
        model = ExamType
        fields = "__all__"

    def validate_weight_percentage(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Weight percentage must be greater than zero."
            )

        if value > 100:
            raise serializers.ValidationError(
                "Weight percentage cannot exceed 100%."
            )

        return value


# ==========================================================
# Exam Serializer
# ==========================================================

class ExamSerializer(serializers.ModelSerializer):

    exam_type_name = serializers.ReadOnlyField(
        source="exam_type.name"
    )

    academic_year_name = serializers.ReadOnlyField(
        source="academic_year.year_name"
    )

    term_name = serializers.ReadOnlyField(
        source="term.name"
    )

    class Meta:
        model = Exam
        fields = "__all__"

    def validate(self, attrs):

        if attrs["start_date"] > attrs["end_date"]:
            raise serializers.ValidationError(
                "Start date cannot be after end date."
            )

        return attrs


# ==========================================================
# Exam Schedule Serializer
# ==========================================================

class ExamScheduleSerializer(serializers.ModelSerializer):

    exam_name = serializers.ReadOnlyField(
        source="exam.exam_name"
    )

    subject_name = serializers.ReadOnlyField(
        source="subject.subject_name"
    )

    teacher_name = serializers.ReadOnlyField(
        source="examiner.__str__"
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
        model = ExamSchedule
        fields = "__all__"

    def validate(self, attrs):

        if attrs["start_time"] >= attrs["end_time"]:
            raise serializers.ValidationError(
                "End time must be after start time."
            )

        queryset = ExamSchedule.objects.filter(
            exam=attrs["exam"],
            subject=attrs["subject"],
            school_class=attrs["school_class"],
            section=attrs["section"],
        )

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "This examination has already been scheduled."
            )

        return attrs


# ==========================================================
# Grade Scale Serializer
# ==========================================================

class GradeScaleSerializer(serializers.ModelSerializer):

    class Meta:
        model = GradeScale
        fields = "__all__"

    def validate(self, attrs):

        if attrs["minimum_score"] > attrs["maximum_score"]:
            raise serializers.ValidationError(
                "Minimum score cannot exceed maximum score."
            )

        if attrs["maximum_score"] > 100:
            raise serializers.ValidationError(
                "Maximum score cannot exceed 100."
            )

        return attrs

# ==========================================================
# Student Mark Serializer
# ==========================================================

class StudentMarkSerializer(serializers.ModelSerializer):

    student_name = serializers.ReadOnlyField(
        source="enrollment.student.__str__"
    )

    subject_name = serializers.ReadOnlyField(
        source="exam_schedule.subject.subject_name"
    )

    exam_name = serializers.ReadOnlyField(
        source="exam_schedule.exam.exam_name"
    )

    class_name = serializers.ReadOnlyField(
        source="exam_schedule.school_class.class_name"
    )

    section_name = serializers.ReadOnlyField(
        source="exam_schedule.section.section_name"
    )

    grade_name = serializers.ReadOnlyField(
        source="grade.grade"
    )

    class Meta:
        model = StudentMark
        fields = "__all__"
        read_only_fields = (
            "percentage",
            "grade",
        )

    def validate(self, attrs):

        marks = attrs["marks_obtained"]
        total = attrs["total_marks"]

        if marks < 0:
            raise serializers.ValidationError(
                "Marks cannot be negative."
            )

        if total <= 0:
            raise serializers.ValidationError(
                "Total marks must be greater than zero."
            )

        if marks > total:
            raise serializers.ValidationError(
                "Marks obtained cannot exceed total marks."
            )

        queryset = StudentMark.objects.filter(
            exam_schedule=attrs["exam_schedule"],
            enrollment=attrs["enrollment"],
        )

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "Marks have already been entered for this student."
            )

        return attrs

    def create(self, validated_data):

        marks = validated_data["marks_obtained"]
        total = validated_data["total_marks"]

        percentage = (marks / total) * 100

        validated_data["percentage"] = round(
            percentage,
            2,
        )

        grade = GradeScale.objects.filter(
            minimum_score__lte=percentage,
            maximum_score__gte=percentage,
        ).first()

        validated_data["grade"] = grade

        return super().create(validated_data)

    def update(self, instance, validated_data):

        marks = validated_data.get(
            "marks_obtained",
            instance.marks_obtained,
        )

        total = validated_data.get(
            "total_marks",
            instance.total_marks,
        )

        percentage = (marks / total) * 100

        validated_data["percentage"] = round(
            percentage,
            2,
        )

        validated_data["grade"] = GradeScale.objects.filter(
            minimum_score__lte=percentage,
            maximum_score__gte=percentage,
        ).first()

        return super().update(
            instance,
            validated_data,
        )


# ==========================================================
# Report Card Serializer
# ==========================================================

class ReportCardSerializer(serializers.ModelSerializer):

    student_name = serializers.ReadOnlyField(
        source="enrollment.student.__str__"
    )

    exam_name = serializers.ReadOnlyField(
        source="exam.exam_name"
    )

    grade_name = serializers.ReadOnlyField(
        source="overall_grade.grade"
    )

    class Meta:
        model = ReportCard
        fields = "__all__"

    def validate(self, attrs):

        if attrs["average_marks"] < 0:
            raise serializers.ValidationError(
                "Average marks cannot be negative."
            )

        if attrs["average_marks"] > 100:
            raise serializers.ValidationError(
                "Average marks cannot exceed 100."
            )

        if attrs["gpa"] < 0:
            raise serializers.ValidationError(
                "GPA cannot be negative."
            )

        return attrs


# ==========================================================
# Result Publication Serializer
# ==========================================================

class ResultPublicationSerializer(serializers.ModelSerializer):

    exam_name = serializers.ReadOnlyField(
        source="exam.exam_name"
    )

    published_by_name = serializers.ReadOnlyField(
        source="published_by.username"
    )

    class Meta:
        model = ResultPublication
        fields = "__all__"

    def validate(self, attrs):

        exam = attrs["exam"]
        publication_date = attrs["publication_date"]

        # Results should not be published before the exam ends
        if publication_date.date() < exam.end_date:
            raise serializers.ValidationError(
                "Results cannot be published before the examination has ended."
            )

        queryset = ResultPublication.objects.filter(
            exam=exam
        )

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "This examination already has a publication record."
            )

        return attrs


# ==========================================================
# Serializer Utilities
# ==========================================================

class StudentResultSerializer(serializers.Serializer):
    """
    Read-only serializer for student examination results.
    """

    student = serializers.CharField(read_only=True)
    admission_number = serializers.CharField(read_only=True)
    subject = serializers.CharField(read_only=True)
    marks = serializers.DecimalField(
        max_digits=6,
        decimal_places=2,
        read_only=True,
    )
    percentage = serializers.DecimalField(
        max_digits=5,
        decimal_places=2,
        read_only=True,
    )
    grade = serializers.CharField(read_only=True)
    remarks = serializers.CharField(read_only=True)


class ClassPerformanceSerializer(serializers.Serializer):
    """
    Read-only serializer for class performance statistics.
    """

    subject = serializers.CharField(read_only=True)
    total_students = serializers.IntegerField(read_only=True)
    average_marks = serializers.DecimalField(
        max_digits=6,
        decimal_places=2,
        read_only=True,
    )
    highest_marks = serializers.DecimalField(
        max_digits=6,
        decimal_places=2,
        read_only=True,
    )
    lowest_marks = serializers.DecimalField(
        max_digits=6,
        decimal_places=2,
        read_only=True,
    )
    pass_rate = serializers.DecimalField(
        max_digits=5,
        decimal_places=2,
        read_only=True,
    )


class GradeDistributionSerializer(serializers.Serializer):
    """
    Read-only serializer for grade distribution reports.
    """

    grade = serializers.CharField(read_only=True)
    total_students = serializers.IntegerField(read_only=True)