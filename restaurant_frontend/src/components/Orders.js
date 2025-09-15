import React, { useState, useEffect } from "react";
import api from "../services/api";

export default function Orders() {
  const [menuItems, setMenuItems] = useState([]);
  const [selectedMenu, setSelectedMenu] = useState("");
  const [quantity, setQuantity] = useState(1);
  const [orders, setOrders] = useState([]);

  useEffect(() => {
    async function fetchMenu() {
      const res = await api.get("/menu/");
      setMenuItems(res.data);
    }
    async function fetchOrders() {
      const res = await api.get("/orders/");
      setOrders(res.data);
    }
    fetchMenu();
    fetchOrders();
  }, []);

  const createOrder = async () => {
    try {
      const res = await api.post("/orders/", {
        menu_id: selectedMenu,
        quantity: quantity,
      });
      alert("Order created successfully!");
      setOrders([...orders, res.data]);
    } catch (err) {
      alert("Error creating order: " + err.response?.data?.detail);
    }
  };

  return (
    <div>
      <h3>Create New Order</h3>
      <select onChange={(e) => setSelectedMenu(e.target.value)}>
        <option value="">Select Menu Item</option>
        {menuItems.map((item) => (
          <option key={item.menu_id} value={item.menu_id}>
            {item.menu_name} - ${item.menu_price}
          </option>
        ))}
      </select>
      <input
        type="number"
        min="1"
        value={quantity}
        onChange={(e) => setQuantity(parseInt(e.target.value))}
      />
      <button onClick={createOrder}>Create Order</button>

      <h3>Recent Orders</h3>
      <table border="1">
        <thead>
          <tr>
            <th>Order ID</th>
            <th>Menu Item</th>
            <th>Quantity</th>
            <th>Total Amount</th>
            <th>Status</th>
          </tr>
        </thead>
        <tbody>
          {orders.map((order) => (
            <tr key={order.order_id}>
              <td>{order.order_id}</td>
              <td>{order.menu?.menu_name || order.menu_id}</td>
              <td>{order.quantity}</td>
              <td>${order.total_amount}</td>
              <td>{order.status}</td>
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}