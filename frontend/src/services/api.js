/**
 * Global Bank PayAssist - API Service
 * Handles all HTTP requests to the backend server
 */
import axios from "axios";
import AsyncStorage from "@react-native-async-storage/async-storage";

// Change this to your backend URL
const API_BASE_URL = "http://10.0.2.2:5000/api"; // Android Emulator
// const API_BASE_URL = "http://localhost:5000/api"; // iOS Simulator
// const API_BASE_URL = "http://YOUR_IP:5000/api"; // Physical Device

const api = axios.create({
  baseURL: API_BASE_URL,
  timeout: 10000,
  headers: { "Content-Type": "application/json" },
});

// Attach JWT token to every request
api.interceptors.request.use(async (config) => {
  const token = await AsyncStorage.getItem("authToken");
  if (token) {
    config.headers.Authorization = `Bearer ${token}`;
  }
  return config;
});

// Auth APIs
export const loginUser = (email, password) =>
  api.post("/users/login", { email, password });

export const registerUser = (name, email, password, phone) =>
  api.post("/users/register", { name, email, password, phone });

// Account APIs
export const getBalance = () => api.get("/accounts/balance");

export const getTransactionHistory = (limit = 20) =>
  api.get(`/accounts/history?limit=${limit}`);

// Chat API
export const sendChatMessage = (message, sessionId, metadata = {}) =>
  api.post("/chat/message", { message, sessionId, metadata });

// Transfer API
export const initiateTransfer = (toAccount, amount, mode, description) =>
  api.post("/transfers/initiate", { toAccount, amount, mode, description });

// Bill Payment API
export const payBill = (billType, amount, billerId) =>
  api.post("/bills/pay", { billType, amount, billerId });

// BPS APIs
export const evaluateBPS = (amount, toAccount, metadata, message) =>
  api.post("/bps/evaluate", { amount, toAccount, messageMetadata: metadata, originalMessage: message });

export const verifyBPS = (answer, questionType) =>
  api.post("/bps/verify", { answer, questionType });

// Alert APIs
export const getAlerts = () => api.get("/alerts/upcoming");

export const markAlertRead = (alertId) =>
  api.put(`/alerts/${alertId}/read`);

export const createScheduledPayment = (data) =>
  api.post("/alerts/create", data);

// Admin APIs
export const getAdminDashboard = () => api.get("/admin/dashboard");

export const getBPSConfig = () => api.get("/admin/bps-config");

export const getFlaggedTransactions = () => api.get("/admin/flagged-transactions");

export default api;
