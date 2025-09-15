import React, { useEffect, useState } from "react";
import { io } from "socket.io-client";

export default function LiveOrders() {
  const [orders, setOrders] = useState([]);

  useEffect(() => {
    // Connect to FastAPI WebSocket
    const socket = io("ws://127.0.0.1:8000", {
      path: "/ws/orders",
      transports: ["websocket"],
    });

    socket.on("connect", () => {
      console.log("Connected to WebSocket");
    });

    socket.on("message", (data) => {
      console.log("New order received:", data);
      setOrders((prev) => [...prev, data]);
    });

    socket.on("disconnect", () => {
      console.log("Disconnected from WebSocket");
    });

    return () => socket.disconnect();
  }, []);

  return (
    <div>
      <h3>Live Orders Feed</h3>
      <ul>
        {orders.map((order, idx) => (
          <li key={idx}>
            Order #{order.order_id} - Menu {order.menu_id} - Qty {order.quantity} - ${order.total_amount}
          </li>
        ))}
      </ul>
    </div>
  );
}