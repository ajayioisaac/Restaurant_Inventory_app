import React, {useState} from "react";
import api from "../services/api";
import {useNavigate} from "react-router-dom";

export default function Login() {
    const [username, setUsername] = useState("");
    const [password, setPassword] = useState("");
    const navigate = useNavigate();

    const handleLogin = async (e) => {
        e.preventDefault();
        try {
            const response = await api.post("/auth/login", {
                username,
                password,
            });
            localStorage.setItem("token", response.data.access_token);
            navigate("dashboard");
        } catch (err) {
            alert("Login failed: " + err.response?.data?.detail);
        }
    };

    return(
        <div>
            <h2>Login</h2>
            <form onSubmit={handleLogin}>
                <input
                type="text"
                placeholder="Username"
                value={username}
                onChange={(e) => setUsername(e.target.value)}
                required
                />
                <input
                type="password"
                placeholder="Password"
                value={password}
                onChange={(e) => setPassword(e.target.value)}
                required
                />
                <button type="submit">Login </button>
            </form>
        </div>
    );
}