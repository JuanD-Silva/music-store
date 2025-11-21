import { useEffect, useState } from "react";
import { createCustomer, fetchEmployees } from "../api";
import type { Employee } from "../types";

interface Props {
  onCustomerCreated: (customerId: number) => void;
}

const CustomerForm: React.FC<Props> = ({ onCustomerCreated }) => {
  const [employees, setEmployees] = useState<Employee[]>([]);
  const [loadingEmployees, setLoadingEmployees] = useState(false);

  const [firstName, setFirstName] = useState("");
  const [lastName, setLastName] = useState("");
  const [email, setEmail] = useState("");

  // 👇 puede ser string ("none") o un id ("5")
  const [supportRepId, setSupportRepId] = useState<string>("none");

  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState<string | null>(null);

  // cargar empleados
  useEffect(() => {
    const load = async () => {
      try {
        setLoadingEmployees(true);
        const data = await fetchEmployees();
        setEmployees(data);
      } catch (err) {
        console.error(err);
        setError("No se pudieron cargar los empleados");
      } finally {
        setLoadingEmployees(false);
      }
    };

    load();
  }, []);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError(null);

    if (!firstName || !lastName || !email) {
      setError("Nombre, apellido y correo son obligatorios");
      return;
    }

    const realSupportRep =
      supportRepId === "none" ? null : Number(supportRepId);

    try {
      setSubmitting(true);

      const payload = {
        first_name: firstName,
        last_name: lastName,
        email,
        company: null,
        address: null,
        city: null,
        state: null,
        country: null,
        postal_code: null,
        phone: null,
        support_rep_id: realSupportRep, // 👈 null o número
      };

      const customer = await createCustomer(payload);
      onCustomerCreated(customer.customer_id);

      setFirstName("");
      setLastName("");
      setEmail("");
      setSupportRepId("none"); // reset
    } catch (err) {
      console.error(err);
      setError("No se pudo crear el cliente");
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="card">
      <h2>Datos del cliente</h2>

      {error && <p className="error">{error}</p>}

      <form onSubmit={handleSubmit}>
        <div className="form-grid">
          <label>
            Nombre
            <input
              value={firstName}
              onChange={(e) => setFirstName(e.target.value)}
              required
            />
          </label>

          <label>
            Apellido
            <input
              value={lastName}
              onChange={(e) => setLastName(e.target.value)}
              required
            />
          </label>

          <label>
            Correo
            <input
              type="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              required
            />
          </label>

          <label>
            Empleado que ayudó
            {loadingEmployees ? (
              <p>Cargando empleados...</p>
            ) : (
              <select
                value={supportRepId}
                onChange={(e) => setSupportRepId(e.target.value)}
              >
                <option value="none">Ninguno</option>

                {employees.map((emp) => (
                  <option key={emp.employee_id} value={emp.employee_id}>
                    {emp.first_name} {emp.last_name}
                    {emp.title ? ` – ${emp.title}` : ""}
                  </option>
                ))}
              </select>
            )}
          </label>
        </div>

        <button type="submit" disabled={submitting || loadingEmployees}>
          {submitting ? "Creando..." : "Crear cliente"}
        </button>
      </form>
    </div>
  );
};

export default CustomerForm;
