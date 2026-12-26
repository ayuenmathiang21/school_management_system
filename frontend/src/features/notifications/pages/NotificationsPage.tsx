import ResourceListPage from "../../shared/pages/ResourceListPage";

export default function NotificationsPage() {
  return <ResourceListPage title="Notifications" description="View notifications delivered to the authenticated user." endpoint="notifications/" />;
}
