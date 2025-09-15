import React, { useEffect, useState } from "react";
import api from "../services/api";
import { BarChart, Bar, XAxis, YAxis, Tooltip, CartesianGrid } from "recharts";

export default function Analytics() {
  const [dailySales, setDailySales] = useState([]);

  useEffect(() => {
    async function fetchData() {
      const res = await api.get("/analytics/daily-sales-by-menu");
      setDailySales(res.data);
    }
    fetchData();
  }, []);

  return (
    <div>
      <h2>Daily Sales by Menu</h2>
      <BarChart width={600} height={300} data={dailySales}>
        <CartesianGrid stroke="#ccc" />
        <XAxis dataKey="menu_name" />
        <YAxis />
        <Tooltip />
        <Bar dataKey="total_sales" fill="#8884d8" />
      </BarChart>
    </div>
  );
}