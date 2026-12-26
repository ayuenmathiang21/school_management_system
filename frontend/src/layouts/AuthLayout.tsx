import { Outlet } from "react-router-dom";

export default function AuthLayout() {
  return (
    <main className="auth-layout">
      <section className="auth-brand-panel">
        <div className="brand-mark large-mark">S</div>
        <h1>School Management System</h1>
        <p>A secure, centralized platform for managing students, academics, attendance, examinations and school operations.</p>
      </section>
      <section className="auth-form-panel"><Outlet /></section>
    </main>
  );
}
