/**
 * PaymentsScreen - Balance, Transfers, Bill Pay, Transaction History
 */
import React, { useState, useEffect, useCallback } from "react";
import {
  View, Text, TextInput, TouchableOpacity, StyleSheet, FlatList,
  Alert, ActivityIndicator, ScrollView, RefreshControl, Modal,
} from "react-native";
import { getBalance, getTransactionHistory, initiateTransfer, payBill } from "../services/api";

const PaymentsScreen = () => {
  const [balance, setBalance] = useState(null);
  const [transactions, setTransactions] = useState([]);
  const [loading, setLoading] = useState(true);
  const [refreshing, setRefreshing] = useState(false);
  const [showTransfer, setShowTransfer] = useState(false);
  const [showBill, setShowBill] = useState(false);

  // Transfer form
  const [toAccount, setToAccount] = useState("");
  const [amount, setAmount] = useState("");
  const [mode, setMode] = useState("IMPS");
  const [description, setDescription] = useState("");

  // Bill form
  const [billType, setBillType] = useState("electricity");
  const [billAmount, setBillAmount] = useState("");
  const [billerId, setBillerId] = useState("");

  const loadData = useCallback(async () => {
    try {
      const [balRes, txnRes] = await Promise.all([getBalance(), getTransactionHistory()]);
      setBalance(balRes.data);
      setTransactions(txnRes.data.transactions || []);
    } catch (error) {
      console.log("Load error:", error.message);
    }
    setLoading(false);
    setRefreshing(false);
  }, []);

  useEffect(() => { loadData(); }, [loadData]);

  const handleTransfer = async () => {
    if (!toAccount || !amount) return Alert.alert("Error", "Fill all fields");
    try {
      const res = await initiateTransfer(toAccount, parseFloat(amount), mode, description);
      Alert.alert("Success", res.data.message || "Transfer initiated!");
      setShowTransfer(false);
      setToAccount(""); setAmount(""); setDescription("");
      loadData();
    } catch (e) {
      Alert.alert("Error", e.response?.data?.message || "Transfer failed");
    }
  };

  const handleBillPay = async () => {
    if (!billAmount) return Alert.alert("Error", "Enter bill amount");
    try {
      const res = await payBill(billType, parseFloat(billAmount), billerId);
      Alert.alert("Success", res.data.message || "Bill paid!");
      setShowBill(false);
      setBillAmount(""); setBillerId("");
      loadData();
    } catch (e) {
      Alert.alert("Error", e.response?.data?.message || "Payment failed");
    }
  };

  if (loading) return <View style={styles.center}><ActivityIndicator size="large" color="#4FC3F7" /></View>;

  return (
    <ScrollView style={styles.container} refreshControl={<RefreshControl refreshing={refreshing} onRefresh={() => { setRefreshing(true); loadData(); }} tintColor="#4FC3F7" />}>
      {/* Balance Card */}
      <View style={styles.balanceCard}>
        <Text style={styles.balLabel}>Available Balance</Text>
        <Text style={styles.balAmount}>₹{(balance?.balance || 0).toLocaleString("en-IN", { minimumFractionDigits: 2 })}</Text>
        <Text style={styles.balAcct}>{balance?.type?.toUpperCase()} • {balance?.accountNumber}</Text>
      </View>

      {/* Action Buttons */}
      <View style={styles.actions}>
        <TouchableOpacity style={styles.actionBtn} onPress={() => setShowTransfer(true)}>
          <Text style={styles.actionIcon}>💸</Text>
          <Text style={styles.actionLabel}>Transfer</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.actionBtn} onPress={() => setShowBill(true)}>
          <Text style={styles.actionIcon}>📄</Text>
          <Text style={styles.actionLabel}>Pay Bill</Text>
        </TouchableOpacity>
        <TouchableOpacity style={styles.actionBtn} onPress={loadData}>
          <Text style={styles.actionIcon}>🔄</Text>
          <Text style={styles.actionLabel}>Refresh</Text>
        </TouchableOpacity>
      </View>

      {/* Transaction History */}
      <View style={styles.section}>
        <Text style={styles.sectionTitle}>Recent Transactions</Text>
        {transactions.length === 0 ? (
          <Text style={styles.emptyText}>No transactions yet</Text>
        ) : (
          transactions.map((txn, i) => (
            <View key={txn._id || i} style={styles.txnRow}>
              <View style={styles.txnLeft}>
                <Text style={styles.txnIcon}>{txn.type === "credit" ? "⬇️" : "⬆️"}</Text>
                <View>
                  <Text style={styles.txnDesc}>{txn.description || txn.type}</Text>
                  <Text style={styles.txnDate}>{new Date(txn.timestamp).toLocaleDateString()}</Text>
                  {txn.bpsRiskScore > 25 && (
                    <Text style={styles.txnBps}>🛡️ BPS: {txn.bpsRiskScore}</Text>
                  )}
                </View>
              </View>
              <Text style={[styles.txnAmount, txn.type === "credit" ? styles.credit : styles.debit]}>
                {txn.type === "credit" ? "+" : "-"}₹{txn.amount?.toLocaleString("en-IN")}
              </Text>
            </View>
          ))
        )}
      </View>

      {/* Transfer Modal */}
      <Modal visible={showTransfer} animationType="slide" transparent>
        <View style={styles.modalOverlay}>
          <View style={styles.modal}>
            <Text style={styles.modalTitle}>💸 Transfer Money</Text>
            <TextInput style={styles.modalInput} placeholder="To Account / UPI" value={toAccount} onChangeText={setToAccount} placeholderTextColor="#78909C" />
            <TextInput style={styles.modalInput} placeholder="Amount (₹)" value={amount} onChangeText={setAmount} keyboardType="numeric" placeholderTextColor="#78909C" />
            <View style={styles.modeRow}>
              {["IMPS", "NEFT", "UPI"].map((m) => (
                <TouchableOpacity key={m} style={[styles.modeBtn, mode === m && styles.modeBtnActive]} onPress={() => setMode(m)}>
                  <Text style={[styles.modeText, mode === m && styles.modeTextActive]}>{m}</Text>
                </TouchableOpacity>
              ))}
            </View>
            <TextInput style={styles.modalInput} placeholder="Description (optional)" value={description} onChangeText={setDescription} placeholderTextColor="#78909C" />
            <TouchableOpacity style={styles.modalBtn} onPress={handleTransfer}><Text style={styles.modalBtnText}>Transfer</Text></TouchableOpacity>
            <TouchableOpacity onPress={() => setShowTransfer(false)}><Text style={styles.cancelText}>Cancel</Text></TouchableOpacity>
          </View>
        </View>
      </Modal>

      {/* Bill Pay Modal */}
      <Modal visible={showBill} animationType="slide" transparent>
        <View style={styles.modalOverlay}>
          <View style={styles.modal}>
            <Text style={styles.modalTitle}>📄 Pay Bill</Text>
            <View style={styles.modeRow}>
              {["electricity", "water", "phone", "broadband"].map((b) => (
                <TouchableOpacity key={b} style={[styles.modeBtn, billType === b && styles.modeBtnActive]} onPress={() => setBillType(b)}>
                  <Text style={[styles.modeText, billType === b && styles.modeTextActive]}>{b}</Text>
                </TouchableOpacity>
              ))}
            </View>
            <TextInput style={styles.modalInput} placeholder="Amount (₹)" value={billAmount} onChangeText={setBillAmount} keyboardType="numeric" placeholderTextColor="#78909C" />
            <TextInput style={styles.modalInput} placeholder="Biller ID" value={billerId} onChangeText={setBillerId} placeholderTextColor="#78909C" />
            <TouchableOpacity style={styles.modalBtn} onPress={handleBillPay}><Text style={styles.modalBtnText}>Pay Bill</Text></TouchableOpacity>
            <TouchableOpacity onPress={() => setShowBill(false)}><Text style={styles.cancelText}>Cancel</Text></TouchableOpacity>
          </View>
        </View>
      </Modal>
    </ScrollView>
  );
};

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#0A1628" },
  center: { flex: 1, justifyContent: "center", alignItems: "center", backgroundColor: "#0A1628" },
  balanceCard: { backgroundColor: "#1565C0", margin: 16, borderRadius: 16, padding: 24, alignItems: "center" },
  balLabel: { color: "#B3E5FC", fontSize: 13 },
  balAmount: { color: "#fff", fontSize: 36, fontWeight: "bold", marginVertical: 8 },
  balAcct: { color: "#B3E5FC", fontSize: 12 },
  actions: { flexDirection: "row", justifyContent: "space-around", marginHorizontal: 16, marginBottom: 16 },
  actionBtn: { alignItems: "center", backgroundColor: "#1A2940", borderRadius: 12, padding: 16, width: 100, borderWidth: 1, borderColor: "#2A3F5F" },
  actionIcon: { fontSize: 28 },
  actionLabel: { color: "#B0BEC5", fontSize: 12, marginTop: 4 },
  section: { marginHorizontal: 16, marginBottom: 16 },
  sectionTitle: { color: "#fff", fontSize: 18, fontWeight: "bold", marginBottom: 12 },
  emptyText: { color: "#546E7A", textAlign: "center", padding: 20 },
  txnRow: { flexDirection: "row", justifyContent: "space-between", alignItems: "center", backgroundColor: "#1A2940", borderRadius: 10, padding: 14, marginBottom: 8, borderWidth: 1, borderColor: "#2A3F5F" },
  txnLeft: { flexDirection: "row", alignItems: "center", flex: 1 },
  txnIcon: { fontSize: 20, marginRight: 10 },
  txnDesc: { color: "#E0E0E0", fontSize: 14 },
  txnDate: { color: "#78909C", fontSize: 11, marginTop: 2 },
  txnBps: { color: "#FF7043", fontSize: 10, marginTop: 2 },
  txnAmount: { fontSize: 16, fontWeight: "bold" },
  credit: { color: "#66BB6A" },
  debit: { color: "#EF5350" },
  modalOverlay: { flex: 1, backgroundColor: "rgba(0,0,0,0.7)", justifyContent: "center", padding: 24 },
  modal: { backgroundColor: "#1A2940", borderRadius: 16, padding: 24 },
  modalTitle: { fontSize: 20, fontWeight: "bold", color: "#fff", textAlign: "center", marginBottom: 16 },
  modalInput: { backgroundColor: "#0D1B2A", borderRadius: 10, padding: 14, fontSize: 15, color: "#fff", marginBottom: 12, borderWidth: 1, borderColor: "#2A3F5F" },
  modeRow: { flexDirection: "row", justifyContent: "center", marginBottom: 12, gap: 8, flexWrap: "wrap" },
  modeBtn: { paddingHorizontal: 14, paddingVertical: 8, borderRadius: 20, borderWidth: 1, borderColor: "#2A3F5F" },
  modeBtnActive: { backgroundColor: "#1565C0", borderColor: "#1565C0" },
  modeText: { color: "#78909C", fontSize: 13 },
  modeTextActive: { color: "#fff" },
  modalBtn: { backgroundColor: "#1976D2", borderRadius: 10, padding: 14, alignItems: "center", marginTop: 8 },
  modalBtnText: { color: "#fff", fontSize: 16, fontWeight: "bold" },
  cancelText: { color: "#EF5350", textAlign: "center", marginTop: 12, fontSize: 14 },
});

export default PaymentsScreen;
