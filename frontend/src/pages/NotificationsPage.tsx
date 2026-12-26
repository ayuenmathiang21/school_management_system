import ResourceListPage from "../features/shared/pages/ResourceListPage";

export default function NotificationsPage() {
  return <ResourceListPage title="Notifications" description="Notifications for the authenticated user." endpoint="notifications/" />;
}
