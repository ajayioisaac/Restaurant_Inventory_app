import React, { useEffect, useState } from "react";
import api from "../services/api";
import { getUserRole, logout } from "../services/auth";

export default function Dashboard() {
  const [dailySales, setDailySales] = useState(null);
  const role = getUserRole();

  useEffect(() => {
    async function fetchData() {
      const response = await api.get("/analytics/daily-sales");
      setDailySales(response.data);
    }
    fetchData();
  }, []);

  return (
    <div>
      <h2>Dashboard ({role})</h2>
      <button onClick={logout}>logout</button>

      {role === "Admin" && <p>Admin: Can manage users, menu, inventory.</p>}
      {role === "Manager" && <p>Manager: Can view reports and manage inventory.</p>}
      {role === "Cashier" && <p>Cashier: Can create orders.</p>}

      <div>
        {dailySales ? (
          <div>
            <p>Total Orders Today: {dailySales.total_orders}</p>
            <p>Total Revenue: ${dailySales.total_revenue}</p>
          </div>
        ) : (
          <p>Loading...</p>
        )}
      </div>
    </div>
  );
}