/**
 * LoginScreen - User Authentication
 */
import React, { useState } from "react";
import {
  View, Text, TextInput, TouchableOpacity, StyleSheet,
  Alert, ActivityIndicator, KeyboardAvoidingView, Platform, ScrollView,
} from "react-native";
import AsyncStorage from "@react-native-async-storage/async-storage";
import { loginUser, registerUser } from "../services/api";

const LoginScreen = ({ navigation }) => {
  const [isLogin, setIsLogin] = useState(true);
  const [name, setName] = useState("");
  const [email, setEmail] = useState("santhosh@globalbank.com");
  const [password, setPassword] = useState("Pass@123");
  const [phone, setPhone] = useState("");
  const [loading, setLoading] = useState(false);

  const handleAuth = async () => {
    if (!email || !password) {
      Alert.alert("Error", "Please fill in all required fields.");
      return;
    }
    setLoading(true);
    try {
      let response;
      if (isLogin) {
        response = await loginUser(email, password);
        const { token, name: userName, isAdmin } = response.data;
        await AsyncStorage.setItem("authToken", token);
        await AsyncStorage.setItem("userName", userName);
        await AsyncStorage.setItem("isAdmin", String(isAdmin));
        await AsyncStorage.setItem("userEmail", email);
        navigation.replace(isAdmin ? "AdminTabs" : "MainTabs");
      } else {
        if (!name || !phone) {
          Alert.alert("Error", "All fields are required for registration.");
          setLoading(false);
          return;
        }
        response = await registerUser(name, email, password, phone);
        Alert.alert("Success", "Registration complete! Please login.", [
          { text: "OK", onPress: () => setIsLogin(true) },
        ]);
      }
    } catch (error) {
      const msg = error.response?.data?.message || "Something went wrong. Check your connection.";
      Alert.alert("Error", msg);
    }
    setLoading(false);
  };

  return (
    <KeyboardAvoidingView style={styles.container} behavior={Platform.OS === "ios" ? "padding" : undefined}>
      <ScrollView contentContainerStyle={styles.scrollContent}>
        {/* Logo / Header */}
        <View style={styles.header}>
          <Text style={styles.bankIcon}>🏦</Text>
          <Text style={styles.title}>Global Bank</Text>
          <Text style={styles.subtitle}>PayAssist</Text>
          <Text style={styles.tagline}>AI-Powered Payment Assistant</Text>
        </View>

        {/* Form */}
        <View style={styles.form}>
          <Text style={styles.formTitle}>{isLogin ? "Login" : "Create Account"}</Text>

          {!isLogin && (
            <TextInput
              style={styles.input}
              placeholder="Full Name"
              value={name}
              onChangeText={setName}
              placeholderTextColor="#999"
            />
          )}

          <TextInput
            style={styles.input}
            placeholder="Email Address"
            value={email}
            onChangeText={setEmail}
            keyboardType="email-address"
            autoCapitalize="none"
            placeholderTextColor="#999"
          />

          <TextInput
            style={styles.input}
            placeholder="Password"
            value={password}
            onChangeText={setPassword}
            secureTextEntry
            placeholderTextColor="#999"
          />

          {!isLogin && (
            <TextInput
              style={styles.input}
              placeholder="Phone Number"
              value={phone}
              onChangeText={setPhone}
              keyboardType="phone-pad"
              placeholderTextColor="#999"
            />
          )}

          <TouchableOpacity style={styles.button} onPress={handleAuth} disabled={loading}>
            {loading ? (
              <ActivityIndicator color="#fff" />
            ) : (
              <Text style={styles.buttonText}>{isLogin ? "Login" : "Register"}</Text>
            )}
          </TouchableOpacity>

          <TouchableOpacity onPress={() => setIsLogin(!isLogin)}>
            <Text style={styles.switchText}>
              {isLogin ? "Don't have an account? Register" : "Already have an account? Login"}
            </Text>
          </TouchableOpacity>

          {isLogin && (
            <View style={styles.demoInfo}>
              <Text style={styles.demoTitle}>Demo Credentials:</Text>
              <Text style={styles.demoText}>Customer: santhosh@globalbank.com / Pass@123</Text>
              <Text style={styles.demoText}>Admin: admin@globalbank.com / Admin@123</Text>
            </View>
          )}
        </View>

        {/* BPS Badge */}
        <View style={styles.bpsBadge}>
          <Text style={styles.bpsText}>🛡️ Protected by Behavioral Payment Shield</Text>
        </View>
      </ScrollView>
    </KeyboardAvoidingView>
  );
};

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#0A1628" },
  scrollContent: { flexGrow: 1, justifyContent: "center", padding: 24 },
  header: { alignItems: "center", marginBottom: 32 },
  bankIcon: { fontSize: 56 },
  title: { fontSize: 32, fontWeight: "bold", color: "#fff", marginTop: 8 },
  subtitle: { fontSize: 22, color: "#4FC3F7", fontWeight: "600" },
  tagline: { fontSize: 13, color: "#90A4AE", marginTop: 4 },
  form: { backgroundColor: "#1A2940", borderRadius: 16, padding: 24 },
  formTitle: { fontSize: 20, fontWeight: "bold", color: "#fff", marginBottom: 16, textAlign: "center" },
  input: {
    backgroundColor: "#0D1B2A", borderRadius: 10, padding: 14, fontSize: 16,
    color: "#fff", marginBottom: 12, borderWidth: 1, borderColor: "#2A3F5F",
  },
  button: {
    backgroundColor: "#1976D2", borderRadius: 10, padding: 16,
    alignItems: "center", marginTop: 8,
  },
  buttonText: { color: "#fff", fontSize: 18, fontWeight: "bold" },
  switchText: { color: "#4FC3F7", textAlign: "center", marginTop: 16, fontSize: 14 },
  demoInfo: {
    marginTop: 20, padding: 12, backgroundColor: "#0D1B2A",
    borderRadius: 8, borderWidth: 1, borderColor: "#2A3F5F",
  },
  demoTitle: { color: "#FFB300", fontSize: 13, fontWeight: "bold", marginBottom: 4 },
  demoText: { color: "#78909C", fontSize: 12 },
  bpsBadge: { alignItems: "center", marginTop: 24 },
  bpsText: { color: "#66BB6A", fontSize: 12 },
});

export default LoginScreen;
