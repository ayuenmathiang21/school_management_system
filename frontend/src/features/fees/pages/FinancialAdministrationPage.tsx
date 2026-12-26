import { useCallback, useEffect, useState } from "react";
import { feeActionsApi } from "../../../api/services/feeApi";
import { normalizeApiError } from "../../../api/error";
import LoadingState from "../../../components/common/LoadingState";
import ErrorState from "../../../components/common/ErrorState";

const rec = (v: unknown): Record<string, unknown> =>
  v && typeof v === "object" ? (v as Record<string, unknown>) : {};

const val = (
  r: Record<string, unknown>,
  keys: string[],
): unknown =>
  keys
    .map((k) => r[k])
    .find((v) => v !== undefined && v !== null) ?? "—";

export default function FinancialAdministrationPage() {
  const [data, setData] = useState<Record<string, unknown>>({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const [
        revenue,
        payments,
        outstanding,
        overdue,
      ] = await Promise.all([
        feeActionsApi.revenueSummary(),
        feeActionsApi.paymentSummary(),
        feeActionsApi.outstandingStudents(),
        feeActionsApi.overdueInvoices(),
      ]);

      setData({
        revenue,
        payments,
        outstanding,
        overdue,
      });
    } catch (e) {
      setError(normalizeApiError(e).message);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    // Backend data loading intentionally updates component state.
    // eslint-disable-next-line react-hooks/set-state-in-effect
    void load();
  }, [load]);

  const action = async (name: "recalc" | "overdue") => {
    setBusy(name);
    setError("");

    try {
      if (name === "recalc") {
        await feeActionsApi.bulkRecalculateBalances();
      } else {
        await feeActionsApi.checkOverdueInvoices();
      }

      await load();
    } catch (e) {
      setError(normalizeApiError(e).message);
    } finally {
      setBusy("");
    }
  };

  if (loading) {
    return <LoadingState />;
  }

  if (error && !Object.keys(data).length) {
    return <ErrorState message={error} />;
  }

  const rev = rec(data.revenue);
  const pay = rec(data.payments);

  const out = Array.isArray(data.outstanding)
    ? data.outstanding
    : [];

  const overdue = Array.isArray(data.overdue)
    ? data.overdue
    : [];

  return (
    <section>
      <div className="page-header">
        <div>
          <h1>Financial Administration</h1>
          <p>
            Live financial summaries and maintenance actions from Django.
          </p>
        </div>

        <div>
          <button
            className="btn btn-secondary"
            disabled={!!busy}
            onClick={() => void action("recalc")}
          >
            {busy === "recalc"
              ? "Recalculating..."
              : "Recalculate Balances"}
          </button>

          {" "}

          <button
            className="btn btn-primary"
            disabled={!!busy}
            onClick={() => void action("overdue")}
          >
            {busy === "overdue"
              ? "Checking..."
              : "Check Overdue Invoices"}
          </button>
        </div>
      </div>

      {error && <ErrorState message={error} />}

      <div className="stats-grid">
        <div className="stat-card">
          <strong>Revenue</strong>
          <span>
            {String(
              val(rev, [
                "total_revenue",
                "revenue",
                "amount",
              ]),
            )}
          </span>
        </div>

        <div className="stat-card">
          <strong>Payments</strong>
          <span>
            {String(
              val(pay, [
                "total_payments",
                "payments",
                "amount",
              ]),
            )}
          </span>
        </div>

        <div className="stat-card">
          <strong>Outstanding Students</strong>
          <span>{out.length}</span>
        </div>

        <div className="stat-card">
          <strong>Overdue Invoices</strong>
          <span>{overdue.length}</span>
        </div>
      </div>

      <div className="table-card">
        <h2>Outstanding Students</h2>

        {out.length ? (
          <div className="table-responsive">
            <table>
              <thead>
                <tr>
                  <th>Student</th>
                  <th>Amount</th>
                  <th>Status</th>
                </tr>
              </thead>

              <tbody>
                {out.slice(0, 20).map((x, i) => {
                  const r = rec(x);

                  return (
                    <tr key={String(r.id ?? i)}>
                      <td>
                        {String(
                          val(r, [
                            "student_name",
                            "student",
                            "name",
                          ]),
                        )}
                      </td>

                      <td>
                        {String(
                          val(r, [
                            "outstanding_amount",
                            "balance",
                            "amount",
                          ]),
                        )}
                      </td>

                      <td>
                        {String(val(r, ["status"]))}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ) : (
          <p>No outstanding students returned.</p>
        )}
      </div>

      <div className="table-card">
        <h2>Overdue Invoices</h2>

        {overdue.length ? (
          <div className="table-responsive">
            <table>
              <thead>
                <tr>
                  <th>Invoice</th>
                  <th>Student</th>
                  <th>Due Date</th>
                  <th>Amount</th>
                </tr>
              </thead>

              <tbody>
                {overdue.slice(0, 20).map((x, i) => {
                  const r = rec(x);

                  return (
                    <tr key={String(r.id ?? i)}>
                      <td>
                        {String(
                          val(r, [
                            "invoice_number",
                            "number",
                            "id",
                          ]),
                        )}
                      </td>

                      <td>
                        {String(
                          val(r, [
                            "student_name",
                            "student",
                          ]),
                        )}
                      </td>

                      <td>
                        {String(val(r, ["due_date"]))}
                      </td>

                      <td>
                        {String(
                          val(r, [
                            "balance",
                            "amount",
                            "total_amount",
                          ]),
                        )}
                      </td>
                    </tr>
                  );
                })}
              </tbody>
            </table>
          </div>
        ) : (
          <p>No overdue invoices returned.</p>
        )}
      </div>
    </section>
  );
}