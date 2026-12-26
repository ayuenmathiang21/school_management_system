import AppRoutes from "../routes/AppRoutes";
import AppProviders from "./AppProviders";

export default function App() {
  return (
    <AppProviders>
      <AppRoutes />
    </AppProviders>
  );
}
