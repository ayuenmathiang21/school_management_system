import ResourceListPage from "../../shared/pages/ResourceListPage";

export default function SettingsPage() {
  return <ResourceListPage title="System Settings" description="Manage system settings. Administrative access is enforced by the backend." endpoint="system-settings/" />;
}
