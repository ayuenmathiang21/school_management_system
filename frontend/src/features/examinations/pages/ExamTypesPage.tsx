
import ExaminationCrudPage from "./ExaminationCrudPage";

export default function ExamTypesPage() {
  return (
    <ExaminationCrudPage
      config={{
        title: "Exam Types",
        description:
          "Define examination types and their contribution weights.",
        endpoint: "exam-types/",
        fields: [
          {
            key: "name",
            label: "Exam Type Name",
            type: "text",
            required: true,
          },
          {
            key: "code",
            label: "Code",
            type: "text",
            required: true,
          },
          {
            key: "description",
            label: "Description",
            type: "textarea",
          },
          {
            key: "weight_percentage",
            label: "Weight Percentage (%)",
            type: "number",
            required: true,
          },
          {
            key: "is_active",
            label: "Active",
            type: "checkbox",
          },
        ],
      }}
    />
  );
}
