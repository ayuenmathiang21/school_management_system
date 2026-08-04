from datetime import date

from rest_framework import serializers

from .models import (
    AttendanceSession,
    AttendanceRecord,
    TeacherAttendance,
    AttendanceSummary,
)


# ==========================================================
# Attendance Session
# ==========================================================

class AttendanceSessionSerializer(serializers.ModelSerializer):

    teacher_name = serializers.ReadOnlyField(
        source="teacher.__str__"
    )

    class_name = serializers.ReadOnlyField(
        source="school_class.class_name"
    )

    section_name = serializers.ReadOnlyField(
        source="section.section_name"
    )

    subject_name = serializers.ReadOnlyField(
        source="subject.subject_name"
    )

    class Meta:
        model = AttendanceSession
        fields = "__all__"

    def validate(self, attrs):

        queryset = AttendanceSession.objects.filter(
            attendance_date=attrs["attendance_date"],
            timetable=attrs["timetable"],
        )

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "Attendance session already exists."
            )

        return attrs


# ==========================================================
# Attendance Record
# ==========================================================

class AttendanceRecordSerializer(serializers.ModelSerializer):

    student_name = serializers.ReadOnlyField(
        source="enrollment.student.__str__"
    )

    class_name = serializers.ReadOnlyField(
        source="enrollment.school_class.class_name"
    )

    section_name = serializers.ReadOnlyField(
        source="enrollment.section.section_name"
    )

    class Meta:
        model = AttendanceRecord
        fields = "__all__"

    def validate(self, attrs):

        queryset = AttendanceRecord.objects.filter(
            session=attrs["session"],
            enrollment=attrs["enrollment"],
        )

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "Attendance has already been recorded."
            )

        return attrs


# ==========================================================
# Teacher Attendance
# ==========================================================

class TeacherAttendanceSerializer(serializers.ModelSerializer):

    teacher_name = serializers.ReadOnlyField(
        source="teacher.__str__"
    )

    class Meta:
        model = TeacherAttendance
        fields = "__all__"

    def validate(self, attrs):

        if attrs["attendance_date"] > date.today():
            raise serializers.ValidationError(
                "Attendance date cannot be in the future."
            )

        queryset = TeacherAttendance.objects.filter(
            teacher=attrs["teacher"],
            attendance_date=attrs["attendance_date"],
        )

        if self.instance:
            queryset = queryset.exclude(pk=self.instance.pk)

        if queryset.exists():
            raise serializers.ValidationError(
                "Attendance already exists for this teacher."
            )

        return attrs


# ==========================================================
# Attendance Summary
# ==========================================================

class AttendanceSummarySerializer(serializers.ModelSerializer):

    student_name = serializers.ReadOnlyField(
        source="enrollment.student.__str__"
    )

    class_name = serializers.ReadOnlyField(
        source="enrollment.school_class.class_name"
    )

    section_name = serializers.ReadOnlyField(
        source="enrollment.section.section_name"
    )

    class Meta:
        model = AttendanceSummary
        fields = "__all__"

    def validate(self, attrs):

        total = attrs.get("total_days", 0)

        present = attrs.get("present_days", 0)
        absent = attrs.get("absent_days", 0)
        late = attrs.get("late_days", 0)
        excused = attrs.get("excused_days", 0)

        recorded_days = (
            present +
            absent +
            late +
            excused
        )

        if recorded_days > total:
            raise serializers.ValidationError(
                "Recorded attendance exceeds total school days."
            )

        if total > 0:
            attrs["attendance_percentage"] = round(
                (present / total) * 100,
                2,
            )
        else:
            attrs["attendance_percentage"] = 0

        return attrs