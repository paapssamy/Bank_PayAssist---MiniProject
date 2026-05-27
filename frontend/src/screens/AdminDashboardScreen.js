/**
 * AdminDashboardScreen - Admin Analytics, BPS Config, Flagged Transactions
 */
import React, { useState, useEffect } from "react";
import { View, Text, StyleSheet, ScrollView, ActivityIndicator, TouchableOpacity, Alert } from "react-native";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { getAdminDashboard, getBPSConfig, getFlaggedTransactions } from "../services/api";

const AdminDashboardScreen = ({ navigation }) => {
  const [dashboard, setDashboard] = useState(null);
  const [bpsConfig, setBpsConfig] = useState(null);
  const [flagged, setFlagged] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    (async () => {
      try {
        const [dRes, bRes, fRes] = await Promise.all([getAdminDashboard(), getBPSConfig(), getFlaggedTransactions()]);
        setDashboard(dRes.data.dashboard);
        setBpsConfig(bRes.data.config);
        setFlagged(fRes.data.transactions || []);
      } catch (e) { console.log(e); }
      setLoading(false);
    })();
  }, []);

  const handleLogout = async () => {
    await AsyncStorage.multiRemove(["authToken", "userName", "isAdmin", "userEmail"]);
    navigation.replace("Login");
  };

  if (loading) return <View style={styles.center}><ActivityIndicator size="large" color="#4FC3F7" /></View>;

  return (
    <ScrollView style={styles.container}>
      <View style={styles.header}>
        <Text style={styles.headerTitle}>🏦 Admin Dashboard</Text>
        <TouchableOpacity onPress={handleLogout}><Text style={styles.logoutLink}>Logout</Text></TouchableOpacity>
      </View>

      {/* Stats Grid */}
      <View style={styles.grid}>
        <StatCard label="Total Users" value={dashboard?.totalUsers || 0} icon="👥" color="#1565C0" />
        <StatCard label="Transactions" value={dashboard?.totalTransactions || 0} icon="📊" color="#2E7D32" />
        <StatCard label="Volume" value={`₹${((dashboard?.totalVolume||0)/1000).toFixed(1)}K`} icon="💰" color="#E65100" />
        <StatCard label="BPS Flagged" value={dashboard?.bpsFlagged || 0} icon="🛡️" color="#C62828" />
      </View>

      {/* BPS Configuration */}
      {bpsConfig && (
        <View style={styles.card}>
          <Text style={styles.cardTitle}>🛡️ BPS Configuration</Text>
          <ConfigRow label="Low Threshold" value={bpsConfig.lowThreshold} />
          <ConfigRow label="Medium Threshold" value={bpsConfig.mediumThreshold} />
          <ConfigRow label="High Threshold" value={bpsConfig.highThreshold} />
          <ConfigRow label="Cooling Period" value={`${bpsConfig.coolingPeriodMinutes} min`} />
          <Text style={styles.subTitle}>Weights:</Text>
          {Object.entries(bpsConfig.weights || {}).map(([k, v]) => (
            <ConfigRow key={k} label={k.replace(/([A-Z])/g, " $1")} value={`${(v * 100).toFixed(0)}%`} />
          ))}
        </View>
      )}

      {/* Flagged Transactions */}
      <View style={styles.card}>
        <Text style={styles.cardTitle}>🚨 Flagged Transactions ({flagged.length})</Text>
        {flagged.length === 0 ? (
          <Text style={styles.emptyText}>No flagged transactions</Text>
        ) : (
          flagged.map((txn, i) => (
            <View key={i} style={styles.flaggedRow}>
              <View style={{ flex: 1 }}>
                <Text style={styles.flaggedDesc}>{txn.description || "Transfer"}</Text>
                <Text style={styles.flaggedDate}>{new Date(txn.timestamp).toLocaleString()}</Text>
              </View>
              <View style={{ alignItems: "flex-end" }}>
                <Text style={styles.flaggedAmount}>₹{txn.amount?.toLocaleString("en-IN")}</Text>
                <View style={[styles.riskBadge, { backgroundColor: txn.bpsRiskScore > 50 ? "#C62828" : "#E65100" }]}>
                  <Text style={styles.riskText}>Risk: {txn.bpsRiskScore}</Text>
                </View>
              </View>
            </View>
          ))
        )}
      </View>
    </ScrollView>
  );
};

const StatCard = ({ label, value, icon, color }) => (
  <View style={[styles.statCard, { borderLeftColor: color, borderLeftWidth: 4 }]}>
    <Text style={styles.statIcon}>{icon}</Text>
    <Text style={styles.statValue}>{value}</Text>
    <Text style={styles.statLabel}>{label}</Text>
  </View>
);

const ConfigRow = ({ label, value }) => (
  <View style={styles.configRow}>
    <Text style={styles.configLabel}>{label}</Text>
    <Text style={styles.configValue}>{value}</Text>
  </View>
);

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#0A1628" },
  center: { flex: 1, justifyContent: "center", alignItems: "center", backgroundColor: "#0A1628" },
  header: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", padding: 16, backgroundColor: "#1A2940", borderBottomWidth: 1, borderColor: "#2A3F5F" },
  headerTitle: { fontSize: 18, fontWeight: "bold", color: "#fff" },
  logoutLink: { color: "#EF5350", fontSize: 14 },
  grid: { flexDirection: "row", flexWrap: "wrap", padding: 12, gap: 8 },
  statCard: { backgroundColor: "#1A2940", borderRadius: 12, padding: 14, width: "47%", borderWidth: 1, borderColor: "#2A3F5F" },
  statIcon: { fontSize: 22 },
  statValue: { color: "#fff", fontSize: 24, fontWeight: "bold", marginTop: 4 },
  statLabel: { color: "#78909C", fontSize: 12, marginTop: 2 },
  card: { backgroundColor: "#1A2940", margin: 12, borderRadius: 12, padding: 16, borderWidth: 1, borderColor: "#2A3F5F" },
  cardTitle: { color: "#4FC3F7", fontSize: 16, fontWeight: "bold", marginBottom: 12 },
  subTitle: { color: "#B0BEC5", fontSize: 13, fontWeight: "bold", marginTop: 10, marginBottom: 4 },
  configRow: { flexDirection: "row", justifyContent: "space-between", paddingVertical: 6, borderBottomWidth: 1, borderColor: "#1A2940" },
  configLabel: { color: "#B0BEC5", fontSize: 13, textTransform: "capitalize" },
  configValue: { color: "#fff", fontSize: 13, fontWeight: "600" },
  flaggedRow: { flexDirection: "row", justifyContent: "space-between", paddingVertical: 10, borderBottomWidth: 1, borderColor: "#2A3F5F" },
  flaggedDesc: { color: "#E0E0E0", fontSize: 14 },
  flaggedDate: { color: "#78909C", fontSize: 11, marginTop: 2 },
  flaggedAmount: { color: "#EF5350", fontSize: 15, fontWeight: "bold" },
  riskBadge: { borderRadius: 8, paddingHorizontal: 8, paddingVertical: 2, marginTop: 4 },
  riskText: { color: "#fff", fontSize: 10, fontWeight: "bold" },
  emptyText: { color: "#546E7A", textAlign: "center", padding: 16 },
});

export default AdminDashboardScreen;
