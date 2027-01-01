
import { useEffect, useState } from "react";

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
// Load Dropdown Options
// ============================================================

const opts = async (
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
    : Array.isArray(data.results)
      ? data.results
      : [];

  return rows
    .map((x): O => ({
      value: String(x[idField] ?? ""),
      label: label(x),
    }))
    .filter((option) => Boolean(option.value));
};

// ============================================================
// Status Options
// ============================================================

const statusOptions: O[] = [
  "Draft",
  "Scheduled",
  "Ongoing",
  "Completed",
  "Published",
  "Closed",
].map((value) => ({
  value,
  label: value,
}));

// ============================================================
// Exams Page
// ============================================================

export default function ExamsPage() {
  const [types, setTypes] = useState<O[]>([]);
  const [years, setYears] = useState<O[]>([]);
  const [terms, setTerms] = useState<O[]>([]);

  // ==========================================================
  // Load Related Data
  // ==========================================================

  useEffect(() => {
    let active = true;

    const loadOptions = async () => {
      try {
        const [
          typesData,
          yearsData,
          termsData,
        ] = await Promise.all([
          opts(
            "exam-types/",
            "exam_type_id",
            (x) => String(x.name ?? ""),
          ),

          opts(
            "academic-years/",
            "academic_year_id",
            (x) => String(x.year_name ?? ""),
          ),

          opts(
            "terms/",
            "term_id",
            (x) => String(x.name ?? ""),
          ),
        ]);

        if (!active) return;

        setTypes(typesData);
        setYears(yearsData);
        setTerms(termsData);
      } catch (error) {
        console.error(
          "Failed to load examination dropdown options:",
          error,
        );
      }
    };

    void loadOptions();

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
        title: "Examinations",

        description:
          "Create and manage examination periods and status.",

        endpoint: "exams/",

        fields: [
          {
            key: "exam_name",
            label: "Exam name",
            type: "text",
            required: true,
          },
          {
            key: "exam_type",
            label: "Exam type",
            type: "select",
            required: true,
            options: types,
          },
          {
            key: "academic_year",
            label: "Academic year",
            type: "select",
            required: true,
            options: years,
          },
          {
            key: "term",
            label: "Term",
            type: "select",
            required: true,
            options: terms,
          },
          {
            key: "start_date",
            label: "Start date",
            type: "date",
            required: true,
          },
          {
            key: "end_date",
            label: "End date",
            type: "date",
            required: true,
          },
          {
            key: "status",
            label: "Status",
            type: "select",
            options: statusOptions,
          },
          {
            key: "description",
            label: "Description",
            type: "textarea",
          },
        ],

        filters: [
          {
            key: "status",
            label: "Status",
            type: "select",
            options: statusOptions,
          },
        ],
      }}
    />
  );
}
