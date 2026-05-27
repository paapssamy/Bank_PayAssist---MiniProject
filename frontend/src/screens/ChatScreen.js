/**
 * ChatScreen - AI Chatbot Interface with BPS Alerts
 * Features: Real-time chat, NLP intent display, BPS risk indicators, typing metadata capture
 */
import React, { useState, useRef, useEffect } from "react";
import {
  View, Text, TextInput, TouchableOpacity, FlatList, StyleSheet,
  KeyboardAvoidingView, Platform, ActivityIndicator,
} from "react-native";
import { sendChatMessage } from "../services/api";

const ChatScreen = () => {
  const [messages, setMessages] = useState([
    { id: "welcome", sender: "bot", text: "Welcome to Global Bank PayAssist! 🏦\n\nI can help you:\n• Check your balance\n• Transfer money\n• Pay bills\n• View transactions\n\nType your request or say 'help' for options.", timestamp: new Date() },
  ]);
  const [input, setInput] = useState("");
  const [loading, setLoading] = useState(false);
  const [sessionId] = useState("session_" + Date.now());
  const [typingStart, setTypingStart] = useState(null);
  const [corrections, setCorrections] = useState(0);
  const flatListRef = useRef(null);

  // Track typing metadata for BPS
  const handleTextChange = (text) => {
    if (!typingStart && text.length > 0) setTypingStart(Date.now());
    if (text.length < input.length) setCorrections((c) => c + 1);
    setInput(text);
  };

  const sendMessage = async () => {
    if (!input.trim() || loading) return;
    const userMsg = input.trim();
    const typingDuration = typingStart ? (Date.now() - typingStart) / 1000 : 5;
    const typingSpeed = Math.round(userMsg.length / Math.max(typingDuration, 0.5));

    // Add user message
    const userEntry = { id: "u_" + Date.now(), sender: "user", text: userMsg, timestamp: new Date() };
    setMessages((prev) => [...prev, userEntry]);
    setInput("");
    setTypingStart(null);
    setCorrections(0);
    setLoading(true);

    try {
      const response = await sendChatMessage(userMsg, sessionId, {
        typingSpeed,
        corrections,
        messageLength: userMsg.length,
      });

      const { response: botReply, nlp, data, bpsAlert } = response.data;

      // Build bot message with NLP info
      let botText = botReply || "I'm processing your request...";
      const botEntry = {
        id: "b_" + Date.now(), sender: "bot", text: botText,
        intent: nlp?.intent, confidence: nlp?.confidence,
        bpsAlert, bpsResult: data?.bpsResult, timestamp: new Date(),
      };

      setMessages((prev) => [...prev, botEntry]);
    } catch (error) {
      setMessages((prev) => [...prev, {
        id: "e_" + Date.now(), sender: "bot",
        text: "Sorry, I'm having trouble connecting. Please try again.",
        timestamp: new Date(), isError: true,
      }]);
    }
    setLoading(false);
  };

  // Quick reply buttons
  const quickReplies = ["Check Balance", "Transfer Money", "Pay Bill", "History", "Help"];

  const renderMessage = ({ item }) => {
    const isUser = item.sender === "user";
    return (
      <View style={[styles.msgRow, isUser ? styles.msgRowUser : styles.msgRowBot]}>
        <View style={[styles.bubble, isUser ? styles.bubbleUser : styles.bubbleBot, item.isError && styles.bubbleError]}>
          <Text style={[styles.msgText, isUser && styles.msgTextUser]}>{item.text}</Text>

          {/* NLP Intent Badge */}
          {item.intent && (
            <View style={styles.intentBadge}>
              <Text style={styles.intentText}>
                🧠 {item.intent} ({Math.round((item.confidence || 0) * 100)}%)
              </Text>
            </View>
          )}

          {/* BPS Alert */}
          {item.bpsResult && (
            <View style={[styles.bpsBadge, { backgroundColor: getBPSColor(item.bpsResult.riskLevel) }]}>
              <Text style={styles.bpsTitle}>
                🛡️ BPS Risk Score: {item.bpsResult.compositeScore}/100
              </Text>
              <Text style={styles.bpsDetail}>
                Level: {item.bpsResult.riskLevel.toUpperCase()} | Action: {item.bpsResult.action}
              </Text>
              {item.bpsResult.details && (
                <Text style={styles.bpsScores}>
                  Typing: {item.bpsResult.details.typingPatternScore} | Urgency: {item.bpsResult.details.languageUrgencyScore} | Anomaly: {item.bpsResult.details.transactionAnomalyScore} | Session: {item.bpsResult.details.sessionBehaviorScore}
                </Text>
              )}
            </View>
          )}

          <Text style={styles.timeText}>
            {new Date(item.timestamp).toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" })}
          </Text>
        </View>
      </View>
    );
  };

  return (
    <KeyboardAvoidingView style={styles.container} behavior={Platform.OS === "ios" ? "padding" : undefined}>
      {/* Header */}
      <View style={styles.header}>
        <Text style={styles.headerTitle}>🏦 PayAssist Chat</Text>
        <Text style={styles.headerSub}>AI Banking Assistant with BPS Protection</Text>
      </View>

      {/* Messages */}
      <FlatList
        ref={flatListRef}
        data={messages}
        renderItem={renderMessage}
        keyExtractor={(item) => item.id}
        contentContainerStyle={styles.msgList}
        onContentSizeChange={() => flatListRef.current?.scrollToEnd({ animated: true })}
      />

      {/* Quick Replies */}
      <View style={styles.quickRow}>
        {quickReplies.map((qr) => (
          <TouchableOpacity key={qr} style={styles.quickBtn} onPress={() => { setInput(qr); }}>
            <Text style={styles.quickText}>{qr}</Text>
          </TouchableOpacity>
        ))}
      </View>

      {/* Input */}
      <View style={styles.inputRow}>
        <TextInput
          style={styles.input}
          placeholder="Type your message..."
          placeholderTextColor="#78909C"
          value={input}
          onChangeText={handleTextChange}
          onSubmitEditing={sendMessage}
          returnKeyType="send"
          editable={!loading}
        />
        <TouchableOpacity style={[styles.sendBtn, loading && styles.sendBtnDisabled]} onPress={sendMessage} disabled={loading}>
          {loading ? <ActivityIndicator color="#fff" size="small" /> : <Text style={styles.sendText}>➤</Text>}
        </TouchableOpacity>
      </View>
    </KeyboardAvoidingView>
  );
};

function getBPSColor(level) {
  switch (level) {
    case "low": return "#1B5E20";
    case "medium": return "#E65100";
    case "high": return "#B71C1C";
    case "critical": return "#880E4F";
    default: return "#37474F";
  }
}

const styles = StyleSheet.create({
  container: { flex: 1, backgroundColor: "#0A1628" },
  header: { backgroundColor: "#1A2940", paddingVertical: 14, paddingHorizontal: 20, borderBottomWidth: 1, borderColor: "#2A3F5F" },
  headerTitle: { fontSize: 18, fontWeight: "bold", color: "#fff" },
  headerSub: { fontSize: 11, color: "#4FC3F7", marginTop: 2 },
  msgList: { padding: 12, paddingBottom: 4 },
  msgRow: { marginBottom: 10 },
  msgRowUser: { alignItems: "flex-end" },
  msgRowBot: { alignItems: "flex-start" },
  bubble: { maxWidth: "82%", borderRadius: 16, padding: 12 },
  bubbleUser: { backgroundColor: "#1565C0", borderBottomRightRadius: 4 },
  bubbleBot: { backgroundColor: "#1A2940", borderBottomLeftRadius: 4, borderWidth: 1, borderColor: "#2A3F5F" },
  bubbleError: { borderColor: "#C62828" },
  msgText: { fontSize: 15, color: "#E0E0E0", lineHeight: 21 },
  msgTextUser: { color: "#fff" },
  timeText: { fontSize: 10, color: "#607D8B", marginTop: 4, textAlign: "right" },
  intentBadge: { backgroundColor: "#263238", borderRadius: 8, paddingHorizontal: 8, paddingVertical: 3, marginTop: 6, alignSelf: "flex-start" },
  intentText: { fontSize: 10, color: "#80CBC4" },
  bpsBadge: { borderRadius: 8, padding: 8, marginTop: 8 },
  bpsTitle: { fontSize: 12, fontWeight: "bold", color: "#fff" },
  bpsDetail: { fontSize: 11, color: "#FFCDD2", marginTop: 2 },
  bpsScores: { fontSize: 10, color: "#FFECB3", marginTop: 2 },
  quickRow: { flexDirection: "row", flexWrap: "wrap", paddingHorizontal: 12, paddingBottom: 4, gap: 6 },
  quickBtn: { backgroundColor: "#1A2940", borderRadius: 16, paddingHorizontal: 12, paddingVertical: 6, borderWidth: 1, borderColor: "#2A3F5F" },
  quickText: { color: "#4FC3F7", fontSize: 12 },
  inputRow: { flexDirection: "row", padding: 12, backgroundColor: "#0D1B2A", borderTopWidth: 1, borderColor: "#2A3F5F" },
  input: { flex: 1, backgroundColor: "#1A2940", borderRadius: 24, paddingHorizontal: 16, paddingVertical: 10, fontSize: 15, color: "#fff", marginRight: 8 },
  sendBtn: { backgroundColor: "#1976D2", borderRadius: 24, width: 48, height: 48, justifyContent: "center", alignItems: "center" },
  sendBtnDisabled: { backgroundColor: "#37474F" },
  sendText: { color: "#fff", fontSize: 20 },
});

export default ChatScreen;
