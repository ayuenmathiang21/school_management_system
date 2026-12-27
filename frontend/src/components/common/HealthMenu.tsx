
import { useEffect, useRef, useState } from "react";

interface HealthItem {
  label: string;
  value: string;
}

interface HealthMenuProps {
  status?: string;
  items?: HealthItem[];
}

export default function HealthMenu({
  status,
  items = [],
}: HealthMenuProps) {
  const [open, setOpen] = useState(false);

  const menuRef = useRef<HTMLDivElement>(null);

  // Close dropdown when clicking outside or pressing Escape.
  useEffect(() => {
    if (!open) return;

    const handleClick = (event: MouseEvent) => {
      if (
        menuRef.current &&
        !menuRef.current.contains(event.target as Node)
      ) {
        setOpen(false);
      }
    };

    const handleKey = (event: KeyboardEvent) => {
      if (event.key === "Escape") {
        setOpen(false);
      }
    };

    document.addEventListener("mousedown", handleClick);
    document.addEventListener("keydown", handleKey);

    return () => {
      document.removeEventListener("mousedown", handleClick);
      document.removeEventListener("keydown", handleKey);
    };
  }, [open]);

  const currentStatus = status ?? "checking";

  return (
    <div className="health-menu" ref={menuRef}>
      <button
        type="button"
        className="health-trigger"
        aria-expanded={open}
        aria-haspopup="dialog"
        aria-label={`System health: ${currentStatus}`}
        title="System health"
        onClick={() => setOpen((value) => !value)}
      >
        <span
          className={`health-dot ${status ?? "checking"}`}
          aria-hidden="true"
        />
      </button>

      {open && (
        <div
          className="health-dropdown"
          role="dialog"
          aria-label="System health"
        >
          <div className="panel-heading">
            <h2>System health</h2>

            <span
              className={`health-pill ${status ?? "checking"}`}
            >
              {currentStatus}
            </span>
          </div>

          {items.length > 0 ? (
            <div className="health-list">
              {items.map((item) => (
                <div key={item.label}>
                  <span>{item.label}</span>
                  <strong>{item.value}</strong>
                </div>
              ))}
            </div>
          ) : (
            <p className="muted-text">
              System health information is not available yet.
            </p>
          )}
        </div>
      )}
    </div>
  );
}
