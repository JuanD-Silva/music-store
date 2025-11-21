// src/components/Cart.tsx
import React, { useState } from "react";
import type { CartItem } from "../types";
import { purchaseTracks, type Invoice } from "../api";

interface Props {
  items: CartItem[];
  customerId: number | null;
  onPurchaseCompleted: (invoice: Invoice) => void;
}

const Cart: React.FC<Props> = ({
  items,
  customerId,
  onPurchaseCompleted,
}) => {
  const [loading, setLoading] = useState(false);

  const total = items.reduce(
    (acc, item) => acc + Number(item.unit_price) * item.quantity,
    0
  );

  const handleCheckout = async () => {
    if (!customerId) {
      alert("Primero crea o selecciona un cliente.");
      return;
    }
    if (items.length === 0) {
      alert("No hay canciones en el carrito.");
      return;
    }

    setLoading(true);
    try {
      const payload = items.map((item) => ({
        track_id: item.track_id,
        quantity: item.quantity,
      }));

      const invoice = await purchaseTracks(customerId, payload);
      onPurchaseCompleted(invoice);
    } catch (error) {
      console.error(error);
      alert("Ocurrió un error realizando la compra.");
    } finally {
      setLoading(false);
    }
  };

  return (
    <div>
      <h2>Resumen de compra</h2>

      {items.length === 0 ? (
        <p>Sin canciones en el carrito.</p>
      ) : (
        <>
          <ul>
            {items.map((item) => (
              <li key={item.track_id}>
                <div className="track-main">
                  <div className="track-title">{item.name}</div>
                  <div className="track-sub">
                    {item.quantity} × $
                    {Number(item.unit_price).toFixed(2)}
                  </div>
                </div>
              </li>
            ))}
          </ul>

          <p className="cart-total">
            Total: ${total.toFixed(2)}
          </p>
        </>
      )}

      <button
        disabled={items.length === 0 || !customerId || loading}
        onClick={handleCheckout}
        style={{ marginTop: "1rem", width: "100%" }}
      >
        {loading ? "Procesando..." : "Confirmar compra"}
      </button>
    </div>
  );
};

export default Cart;
