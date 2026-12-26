import {
  useEffect,
  useState,
} from "react";

import ExaminationCrudPage from "./ExaminationCrudPage";

import { apiClient } from "../../../api/axios";

type O = {
  value: string;
  label: string;
};

const load = async (
  path: string,
  label: (x: Record<string, unknown>) => string,
): Promise<O[]> => {
  const response = await apiClient.get(path, {
    params: {
      page_size: 100,
    },
  });

  const data = response.data;

  const rows: Record<string, unknown>[] =
    Array.isArray(data)
      ? data
      : Array.isArray(data.results)
        ? data.results
        : [];

  return rows
    .map((x: Record<string, unknown>): O => {
      const entry = Object.entries(x).find(
        ([key]) =>
          key.endsWith("_id") ||
          key === "id",
      );

      return {
        value: String(entry?.[1] ?? ""),
        label: label(x),
      };
    })
    .filter(
      (option: O) => Boolean(option.value),
    );
};

export default function StudentMarksPage() {
  const [schedules, setSchedules] =
    useState<O[]>([]);

  const [enrollments, setEnrollments] =
    useState<O[]>([]);

  useEffect(() => {
    void Promise.all([
      load(
        "exam-schedules/",
        (x) =>
          `${String(
            x.exam_name ?? "",
          )} · ${String(
            x.subject_name ?? "",
          )} · ${String(
            x.class_name ?? "",
          )}`,
      ),

      load(
        "student-enrollments/",
        (x) =>
          String(
            x.student_name ??
              x.enrollment_id ??
              "",
          ),
      ),
    ]).then(
      ([
        schedulesData,
        enrollmentsData,
      ]) => {
        setSchedules(schedulesData);
        setEnrollments(
          enrollmentsData,
        );
      },
    );
  }, []);

  return (
    <ExaminationCrudPage
      config={{
        title: "Student Marks",

        description:
          "Enter and maintain marks. Percentage and grade are calculated by Django.",

        endpoint: "student-marks/",

        fields: [
          {
            key: "exam_schedule",
            label: "Exam schedule",
            type: "select",
            required: true,
            options: schedules,
          },

          {
            key: "enrollment",
            label: "Student enrollment",
            type: "select",
            required: true,
            options: enrollments,
          },

          {
            key: "marks_obtained",
            label: "Marks obtained",
            type: "number",
            required: true,
          },

          {
            key: "total_marks",
            label: "Total marks",
            type: "number",
            required: true,
          },

          {
            key: "remarks",
            label: "Remarks",
            type: "textarea",
          },

          {
            key: "verified",
            label: "Verified",
            type: "checkbox",
          },
        ],

        filters: [
          {
            key: "exam",
            label: "Exam ID",
            type: "text",
          },

          {
            key: "grade",
            label: "Grade",
            type: "text",
          },
        ],
      }}
    />
  );
}