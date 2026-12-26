import { useEffect, useState } from "react";

import ExaminationCrudPage from "./ExaminationCrudPage";

import { apiClient } from "../../../api/axios";

type O = {
  value: string;
  label: string;
};

const opts = async (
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

const statusOptions: O[] = [
  "Draft",
  "Scheduled",
  "Ongoing",
  "Completed",
  "Published",
  "Closed",
].map(
  (value): O => ({
    value,
    label: value,
  }),
);

export default function ExamsPage() {
  const [types, setTypes] =
    useState<O[]>([]);

  const [years, setYears] =
    useState<O[]>([]);

  const [terms, setTerms] =
    useState<O[]>([]);

  useEffect(() => {
    void Promise.all([
      opts(
        "exam-types/",
        (x) => String(x.name),
      ),

      opts(
        "academic-years/",
        (x) => String(x.year_name),
      ),

      opts(
        "terms/",
        (x) => String(x.name),
      ),
    ]).then(
      ([
        typesData,
        yearsData,
        termsData,
      ]) => {
        setTypes(typesData);
        setYears(yearsData);
        setTerms(termsData);
      },
    );
  }, []);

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