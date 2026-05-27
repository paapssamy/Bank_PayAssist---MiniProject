/**
 * AlertsScreen - Payment Reminders, BPS Security Alerts, Scheduled Payments
 */
import React, { useState, useEffect } from "react";
import { View, Text, TouchableOpacity, StyleSheet, FlatList, ActivityIndicator, RefreshControl } from "react-native";
import { getAlerts, markAlertRead } from "../services/api";

const AlertsScreen = () => {
  const [alerts, setAlerts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [filter, setFilter] = useState("all");

  const loadAlerts = async () => {
    try {
      const res = await getAlerts();
      setAlerts(res.data.alerts || []);
    } catch (e) { console.log("Alerts error:", e.message); }
    setLoading(false); setRefreshing(false);
  };

  useEffect(() => { loadAlerts(); }, []);

  const handleRead = async (id) => {
    try {
      await markAlertRead(id);
      setAlerts((prev) => prev.map((a) => (a._id === id ? { ...a, isRead: true } : a)));
    } catch (e) { console.log(e); }
  };

  const filtered = filter === "all" ? alerts : alerts.filter((a) => a.type === filter);

  const getAlertIcon = (type) => {
    switch (type) {
      case "payment_reminder": return "📅";
      case "bps_security": return "🛡️";
      case "low_balance": return "⚠️";
      case "spending_alert": return "📊";
      default: return "🔔";
    }
  };

  const getPriorityColor = (p) => {
    switch (p) { case "high": return "#EF5350"; case "medium": return "#FFB300"; default: return "#66BB6A"; }
  };

  const renderAlert = ({ item }) => (
    <TouchableOpacity style={[styles.alertCard, !item.isRead && styles.unread]} onPress={() => handleRead(item._id)}>
      <View style={styles.alertHeader}>
        <Text style={styles.alertIcon}>{getAlertIcon(item.type)}</Text>
        <View style={{ flex: 1 }}>
          <Text style={styles.alertTitle}>{item.title}</Text>
          <Text style={styles.alertType}>{item.type.replace(/_/g, " ").toUpperCase()}</Text>
        </View>
        <View style={[styles.priorityBadge, { backgroundColor: getPriorityColor(item.priority) }]}>
          <Text style={styles.priorityText}>{item.priority}</Text>
        </View>
      </View>
      <Text style={styles.alertMsg}>{item.message}</Text>
      {item.amount && <Text style={styles.alertAmount}>₹{item.amount.toLocaleString("en-IN")}</Text>}
      {item.dueDate && <Text style={styles.alertDate}>Due: {new Date(item.dueDate).toLocaleDateString()}</Text>}
      {!item.isRead && <Text style={styles.tapHint}>Tap to mark as read</Text>}
    </TouchableOpacity>
  );

  if (loading) return <View style={styles.center}><ActivityIndicator size="large" color="#4FC3F7" /></View>;

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>🔔 Alerts & Reminders</Text>
        <Text style={styles.headerSub}>{alerts.filter((a) => !a.isRead).length} unread</Text>
      </View>

      <View style={styles.filterRow}>
        {[{ key: "all", label: "All" }, { key: "payment_reminder", label: "📅 Payments" }, { key: "bps_security", label: "🛡️ BPS" }].map((f) => (
          <TouchableOpacity key={f.key} style={[styles.filterBtn, filter === f.key && styles.filterActive]} onPress={() => setFilter(f.key)}>
            <Text style={[styles.filterText, filter === f.key && styles.filterTextActive]}>{f.label}</Text>
          </TouchableOpacity>
        ))}
      </View>

      <FlatList
        data={filtered}
        renderItem={renderAlert}
        keyExtractor={(item) => item._id}
        contentContainerStyle={{ padding: 16 }}
        refreshControl={<RefreshControl refreshing={refreshing} onRefresh={() => { setRefreshing(true); loadAlerts(); }} tintColor="#4FC3F7" />}
        ListEmptyComponent={<Text style={styles.empty}>No alerts to show</Text>}
      />
    </View>
  );
};

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#0A1628" },
  center: { flex: 1, justifyContent: "center", alignItems: "center", backgroundColor: "#0A1628" },
  header: { backgroundColor: "#1A2940", padding: 16, borderBottomWidth: 1, borderColor: "#2A3F5F" },
  headerTitle: { fontSize: 18, fontWeight: "bold", color: "#fff" },
  headerSub: { fontSize: 12, color: "#FFB300", marginTop: 2 },
  filterRow: { flexDirection: "row", padding: 12, gap: 8 },
  filterBtn: { paddingHorizontal: 14, paddingVertical: 8, borderRadius: 20, borderWidth: 1, borderColor: "#2A3F5F" },
  filterActive: { backgroundColor: "#1565C0", borderColor: "#1565C0" },
  filterText: { color: "#78909C", fontSize: 13 },
  filterTextActive: { color: "#fff" },
  alertCard: { backgroundColor: "#1A2940", borderRadius: 12, padding: 16, marginBottom: 10, borderWidth: 1, borderColor: "#2A3F5F" },
  unread: { borderColor: "#4FC3F7", borderLeftWidth: 4 },
  alertHeader: { flexDirection: "row", alignItems: "center", marginBottom: 8 },
  alertIcon: { fontSize: 24, marginRight: 10 },
  alertTitle: { color: "#fff", fontSize: 15, fontWeight: "bold" },
  alertType: { color: "#78909C", fontSize: 10, marginTop: 2 },
  priorityBadge: { borderRadius: 10, paddingHorizontal: 8, paddingVertical: 2 },
  priorityText: { color: "#fff", fontSize: 10, fontWeight: "bold", textTransform: "uppercase" },
  alertMsg: { color: "#B0BEC5", fontSize: 13, lineHeight: 19 },
  alertAmount: { color: "#4FC3F7", fontSize: 15, fontWeight: "bold", marginTop: 4 },
  alertDate: { color: "#78909C", fontSize: 11, marginTop: 2 },
  tapHint: { color: "#546E7A", fontSize: 10, marginTop: 6, fontStyle: "italic" },
  empty: { color: "#546E7A", textAlign: "center", padding: 40, fontSize: 15 },
});

export default AlertsScreen;
