
import {
  useEffect,
  useState,
} from "react";

import ExaminationCrudPage from "./ExaminationCrudPage";
import { apiClient } from "../../../api/axios";

// ============================================================
// Types
// ============================================================

type O = {
  value: string;
  label: string;
};

type ApiRow = Record<string, unknown>;

// ============================================================
// Load Select Options
// ============================================================

const load = async (
  path: string,
  idField: string,
  label: (x: ApiRow) => string,
): Promise<O[]> => {
  const response = await apiClient.get(path, {
    params: {
      page_size: 100,
    },
  });

  const data = response.data;

  const rows: ApiRow[] = Array.isArray(data)
    ? data
    : data.results ?? [];

  return rows
    .map((x): O => ({
      value: String(x[idField] ?? ""),
      label: label(x),
    }))
    .filter((x) => Boolean(x.value));
};

// ============================================================
// Exam Schedules Page
// ============================================================

export default function ExamSchedulesPage() {
  const [exams, setExams] = useState<O[]>([]);
  const [subjects, setSubjects] = useState<O[]>([]);
  const [classes, setClasses] = useState<O[]>([]);
  const [sections, setSections] = useState<O[]>([]);
  const [teachers, setTeachers] = useState<O[]>([]);
  const [rooms, setRooms] = useState<O[]>([]);

  // ==========================================================
  // Load Related Data
  // ==========================================================

  useEffect(() => {
    let active = true;

    const loadData = async () => {
      try {
        const [
          examsData,
          subjectsData,
          classesData,
          sectionsData,
          teachersData,
          roomsData,
        ] = await Promise.all([
          load("exams/", "exam_id", (x) =>
            String(x.exam_name ?? ""),
          ),

          load("subjects/", "subject_id", (x) =>
            String(x.subject_name ?? ""),
          ),

          load("classes/", "class_id", (x) =>
            String(x.class_name ?? ""),
          ),

          load("sections/", "section_id", (x) =>
            String(x.section_name ?? ""),
          ),

          load("teachers/", "teacher_id", (x) =>
            [
              x.first_name,
              x.last_name,
            ]
              .filter(Boolean)
              .map(String)
              .join(" "),
          ),

          load("classrooms/", "classroom_id", (x) =>
            String(x.room_number ?? ""),
          ),
        ]);

        if (!active) return;

        setExams(examsData);
        setSubjects(subjectsData);
        setClasses(classesData);
        setSections(sectionsData);
        setTeachers(teachersData);
        setRooms(roomsData);
      } catch (error) {
        console.error(
          "Failed to load exam schedule dropdown options:",
          error,
        );
      }
    };

    void loadData();

    return () => {
      active = false;
    };
  }, []);

  // ==========================================================
  // Render
  // ==========================================================

  return (
    <ExaminationCrudPage
      config={{
        title: "Exam Schedules",

        description:
          "Schedule each subject examination with room, examiner and marks limits.",

        endpoint: "exam-schedules/",

        fields: [
          {
            key: "exam",
            label: "Exam",
            type: "select",
            required: true,
            options: exams,
          },
          {
            key: "subject",
            label: "Subject",
            type: "select",
            required: true,
            options: subjects,
          },
          {
            key: "school_class",
            label: "Class",
            type: "select",
            required: true,
            options: classes,
          },
          {
            key: "section",
            label: "Section",
            type: "select",
            required: true,
            options: sections,
          },
          {
            key: "examiner",
            label: "Examiner",
            type: "select",
            required: true,
            options: teachers,
          },
          {
            key: "classroom",
            label: "Classroom",
            type: "select",
            required: true,
            options: rooms,
          },
          {
            key: "exam_date",
            label: "Exam date",
            type: "date",
            required: true,
          },
          {
            key: "start_time",
            label: "Start time",
            type: "time",
            required: true,
          },
          {
            key: "end_time",
            label: "End time",
            type: "time",
            required: true,
          },
          {
            key: "total_marks",
            label: "Total marks",
            type: "number",
            required: true,
          },
          {
            key: "passing_marks",
            label: "Passing marks",
            type: "number",
            required: true,
          },
          {
            key: "instructions",
            label: "Instructions",
            type: "textarea",
          },
        ],

        filters: [
          {
            key: "exam",
            label: "Exam",
            type: "select",
            options: exams,
          },
          {
            key: "teacher",
            label: "Teacher",
            type: "select",
            options: teachers,
          },
        ],
      }}
    />
  );
}
