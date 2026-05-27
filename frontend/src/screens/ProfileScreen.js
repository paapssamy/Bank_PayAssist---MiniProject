/**
 * ProfileScreen - User Profile and Settings
 */
import React, { useState, useEffect } from "react";
import { View, Text, TouchableOpacity, StyleSheet, Alert } from "react-native";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { getBalance } from "../services/api";

const ProfileScreen = ({ navigation }) => {
  const [user, setUser] = useState({ name: "", email: "", accountNumber: "", balance: 0, type: "" });

  useEffect(() => {
    (async () => {
      const name = (await AsyncStorage.getItem("userName")) || "";
      const email = (await AsyncStorage.getItem("userEmail")) || "";
      try {
        const res = await getBalance();
        setUser({ name, email, ...res.data });
      } catch {
        setUser({ name, email, accountNumber: "N/A", balance: 0, type: "savings" });
      }
    })();
  }, []);

  const handleLogout = () => {
    Alert.alert("Logout", "Are you sure?", [
      { text: "Cancel" },
      { text: "Logout", style: "destructive", onPress: async () => {
        await AsyncStorage.multiRemove(["authToken", "userName", "isAdmin", "userEmail"]);
        navigation.replace("Login");
      }},
    ]);
  };

  return (
    <View style={styles.container}>
      <View style={styles.header}>
        <View style={styles.avatar}><Text style={styles.avatarText}>{user.name?.charAt(0) || "U"}</Text></View>
        <Text style={styles.name}>{user.name}</Text>
        <Text style={styles.email}>{user.email}</Text>
      </View>

      <View style={styles.card}>
        <InfoRow label="Account Number" value={user.accountNumber} />
        <InfoRow label="Account Type" value={user.type?.toUpperCase()} />
        <InfoRow label="Balance" value={`₹${(user.balance || 0).toLocaleString("en-IN")}`} />
        <InfoRow label="Currency" value={user.currency || "INR"} />
      </View>

      <View style={styles.card}>
        <Text style={styles.cardTitle}>🛡️ Security</Text>
        <Text style={styles.cardText}>Behavioral Payment Shield: Active</Text>
        <Text style={styles.cardText}>Your transactions are monitored by our AI-powered fraud detection system.</Text>
      </View>

      <TouchableOpacity style={styles.logoutBtn} onPress={handleLogout}>
        <Text style={styles.logoutText}>Logout</Text>
      </TouchableOpacity>
    </View>
  );
};

const InfoRow = ({ label, value }) => (
  <View style={styles.infoRow}>
    <Text style={styles.infoLabel}>{label}</Text>
    <Text style={styles.infoValue}>{value || "—"}</Text>
  </View>
);

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#0A1628", padding: 16 },
  header: { alignItems: "center", paddingVertical: 24 },
  avatar: { width: 72, height: 72, borderRadius: 36, backgroundColor: "#1565C0", justifyContent: "center", alignItems: "center" },
  avatarText: { color: "#fff", fontSize: 30, fontWeight: "bold" },
  name: { color: "#fff", fontSize: 22, fontWeight: "bold", marginTop: 12 },
  email: { color: "#78909C", fontSize: 14, marginTop: 4 },
  card: { backgroundColor: "#1A2940", borderRadius: 12, padding: 16, marginBottom: 12, borderWidth: 1, borderColor: "#2A3F5F" },
  cardTitle: { color: "#4FC3F7", fontSize: 16, fontWeight: "bold", marginBottom: 8 },
  cardText: { color: "#B0BEC5", fontSize: 13, lineHeight: 20 },
  infoRow: { flexDirection: "row", justifyContent: "space-between", paddingVertical: 10, borderBottomWidth: 1, borderColor: "#2A3F5F" },
  infoLabel: { color: "#78909C", fontSize: 14 },
  infoValue: { color: "#fff", fontSize: 14, fontWeight: "600" },
  logoutBtn: { backgroundColor: "#C62828", borderRadius: 10, padding: 14, alignItems: "center", marginTop: 16 },
  logoutText: { color: "#fff", fontSize: 16, fontWeight: "bold" },
});

export default ProfileScreen;
