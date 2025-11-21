// src/App.tsx
import { useState } from "react";
import "./App.css";
import type { Track, CartItem } from "./types";
import TrackList from "./components/TrackList";
import CustomerForm from "./components/CustomerForm";
import Cart from "./components/Cart";
import CustomerHistory from "./components/CustomerHistory";
import type { Invoice } from "./api";

type Step = 1 | 2 | 3;

function App() {
  const [step, setStep] = useState<Step>(1);

  const [cartItems, setCartItems] = useState<CartItem[]>([]);
  const [selectedCustomerId, setSelectedCustomerId] = useState<number | null>(
    null
  );
  const [lastInvoice, setLastInvoice] = useState<Invoice | null>(null);

  const handleAddToCart = (track: Track) => {
    // track.unit_price viene del backend como string
    const price = parseFloat(track.unit_price);

    setCartItems((prev) => {
      const existing = prev.find((item) => item.track_id === track.track_id);
      if (existing) {
        return prev.map((item) =>
          item.track_id === track.track_id
            ? { ...item, quantity: item.quantity + 1 }
            : item
        );
      }
      return [
        ...prev,
        {
          track_id: track.track_id,
          name: track.name,
          unit_price: price, // number
          quantity: 1,
        },
      ];
    });
  };

  const handleCustomerCreated = (customerId: number) => {
    setSelectedCustomerId(customerId);
  };

  const handlePurchaseCompleted = (invoice: Invoice) => {
    setLastInvoice(invoice);
    setCartItems([]);
    setStep(3);
  };

  const resetFlow = () => {
    setCartItems([]);
    setSelectedCustomerId(null);
    setLastInvoice(null);
    setStep(1);
  };

  const canContinueToStep2 = cartItems.length > 0;

  return (
    <div>
      <h1>Catálogo de Canciones</h1>

      {/* Stepper */}
      <div className="stepper">
        <div className={`step ${step === 1 ? "active" : ""}`}>
          <span>1</span> Selección de canciones
        </div>
        <div className={`step ${step === 2 ? "active" : ""}`}>
          <span>2</span> Datos del cliente &amp; compra
        </div>
        <div className={`step ${step === 3 ? "active" : ""}`}>
          <span>3</span> Comprobante
        </div>
      </div>

      {/* PASO 1 */}
      {step === 1 && (
        <div className="app-layout">
          <div>
            <TrackList onAddToCart={handleAddToCart} />
          </div>
          <div>
            <h2>Carrito</h2>
            {cartItems.length === 0 ? (
              <p>Sin canciones en el carrito.</p>
            ) : (
              <>
                <ul>
                  {cartItems.map((item) => (
                    <li key={item.track_id}>
                      <div className="track-main">
                        <div className="track-title">{item.name}</div>
                        <div className="track-sub">
                          {item.quantity} × ${item.unit_price.toFixed(2)}
                        </div>
                      </div>
                    </li>
                  ))}
                </ul>
                <p className="cart-total">
                  Total: $
                  {cartItems
                    .reduce(
                      (acc, item) => acc + item.unit_price * item.quantity,
                      0
                    )
                    .toFixed(2)}
                </p>
              </>
            )}

            <button
              style={{ marginTop: "1rem", width: "100%" }}
              disabled={!canContinueToStep2}
              onClick={() => setStep(2)}
            >
              Continuar con estos productos
            </button>
          </div>
        </div>
      )}

      {/* PASO 2 */}
      {step === 2 && (
        <div className="app-layout">
          <div>
            <button
              style={{ marginBottom: "0.75rem" }}
              onClick={() => setStep(1)}
            >
              ← Volver a canciones
            </button>

            <CustomerForm onCustomerCreated={handleCustomerCreated} />

            <Cart
              items={cartItems}
              customerId={selectedCustomerId}
              onPurchaseCompleted={handlePurchaseCompleted}
            />
          </div>

          <div>
            <h2>Histórico del Cliente</h2>
            {selectedCustomerId ? (
              <CustomerHistory customerId={selectedCustomerId} />
            ) : (
              <p>Primero crea un cliente para ver su histórico.</p>
            )}
          </div>
        </div>
      )}

      {/* PASO 3: comprobante */}
      {step === 3 && lastInvoice && (
        <div className="receipt-page">
          <div className="receipt-card">
            <h2>Compra realizada 🎉</h2>
            <p>
              <strong>Factura #</strong> {lastInvoice.invoice_id}
            </p>
            <p>
              <strong>Fecha:</strong>{" "}
              {new Date(lastInvoice.invoice_date).toLocaleString()}
            </p>
            <p>
              <strong>Total:</strong>{" "}
              ${Number(lastInvoice.total).toFixed(2)}
            </p>

            {lastInvoice.employee && (
              <p>
                <strong>Empleado que atendió:</strong>{" "}
                <span className="badge">
                  {lastInvoice.employee.first_name}{" "}
                  {lastInvoice.employee.last_name}
                  {lastInvoice.employee.title
                    ? ` – ${lastInvoice.employee.title}`
                    : ""}
                </span>
              </p>
            )}

            <h3 style={{ marginTop: "1rem", marginBottom: "0.5rem" }}>
              Detalle de la compra
            </h3>
            <ul>
              {lastInvoice.lines.map((line) => (
                <li key={line.track_id}>
                  <div className="track-main">
                    <div className="track-title">{line.track_name}</div>
                    <div className="track-sub">
                      {line.quantity} × $
                      {Number(line.unit_price).toFixed(2)} = $
                      {Number(line.line_total).toFixed(2)}
                    </div>
                  </div>
                </li>
              ))}
            </ul>

            <button
              style={{ marginTop: "1.25rem", width: "100%" }}
              onClick={resetFlow}
            >
              Volver al catálogo
            </button>
          </div>
        </div>
      )}
    </div>
  );
}

export default App;
