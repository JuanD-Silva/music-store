import React, { useEffect, useState } from "react";
import { fetchCustomerHistory } from "../api";

interface Props {
  customerId: number | null;
}

const CustomerHistory: React.FC<Props> = ({ customerId }) => {
  const [history, setHistory] = useState<any | null>(null);

  useEffect(() => {
    if (!customerId) return;
    fetchCustomerHistory(customerId).then(setHistory).catch(console.error);
  }, [customerId]);

  if (!customerId) return null;
  if (!history) return <p>Cargando histórico...</p>;

  return (
    <div>
      <h2>Histórico del Cliente</h2>
      <p>
        {history.customer.first_name} {history.customer.last_name} (
        {history.customer.email})
      </p>
      {history.invoices.map((inv: any) => (
        <div
          key={inv.invoice_id}
          style={{ border: "1px solid #ccc", margin: "8px 0", padding: "8px" }}
        >
          <p>
            <strong>Factura #{inv.invoice_id}</strong> – Fecha:{" "}
            {new Date(inv.invoice_date).toLocaleString()} – Total: $
            {inv.total}
          </p>
          {inv.employee && (
            <p>
              <em>Empleado que ayudó:</em> {inv.employee.first_name}{" "}
              {inv.employee.last_name} ({inv.employee.title || "Sin título"})
            </p>
          )}
          <ul>
            {inv.lines.map((line: any, idx: number) => (
              <li key={idx}>
                {line.track_name} – {line.quantity} x ${line.unit_price} = $
                {line.line_total}
              </li>
            ))}
          </ul>
        </div>
      ))}
    </div>
  );
};

export default CustomerHistory;
