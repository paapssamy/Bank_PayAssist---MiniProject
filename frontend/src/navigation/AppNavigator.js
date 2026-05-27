/**
 * AppNavigator - Navigation Structure
 * Stack: Login → MainTabs (Customer) / AdminTabs (Admin)
 * Bottom Tabs: Chat | Payments | Alerts | Profile
 */
import React from "react";
import { NavigationContainer } from "@react-navigation/native";
import { createNativeStackNavigator } from "@react-navigation/native-stack";
import { createBottomTabNavigator } from "@react-navigation/bottom-tabs";

import LoginScreen from "../screens/LoginScreen";
import ChatScreen from "../screens/ChatScreen";
import PaymentsScreen from "../screens/PaymentsScreen";
import AlertsScreen from "../screens/AlertsScreen";
import ProfileScreen from "../screens/ProfileScreen";
import AdminDashboardScreen from "../screens/AdminDashboardScreen";

const Stack = createNativeStackNavigator();
const Tab = createBottomTabNavigator();

// Customer Bottom Tabs
function MainTabs() {
  return (
    <Tab.Navigator
      screenOptions={{
        headerShown: false,
        tabBarStyle: { backgroundColor: "#0D1B2A", borderTopColor: "#2A3F5F", height: 60, paddingBottom: 6 },
        tabBarActiveTintColor: "#4FC3F7",
        tabBarInactiveTintColor: "#546E7A",
        tabBarLabelStyle: { fontSize: 11 },
      }}
    >
      <Tab.Screen name="Chat" component={ChatScreen} options={{ tabBarLabel: "💬 Chat", tabBarIcon: () => null }} />
      <Tab.Screen name="Payments" component={PaymentsScreen} options={{ tabBarLabel: "💳 Payments", tabBarIcon: () => null }} />
      <Tab.Screen name="Alerts" component={AlertsScreen} options={{ tabBarLabel: "🔔 Alerts", tabBarIcon: () => null }} />
      <Tab.Screen name="Profile" component={ProfileScreen} options={{ tabBarLabel: "👤 Profile", tabBarIcon: () => null }} />
    </Tab.Navigator>
  );
}

// Admin Bottom Tabs
function AdminTabs() {
  return (
    <Tab.Navigator
      screenOptions={{
        headerShown: false,
        tabBarStyle: { backgroundColor: "#0D1B2A", borderTopColor: "#2A3F5F", height: 60, paddingBottom: 6 },
        tabBarActiveTintColor: "#FF7043",
        tabBarInactiveTintColor: "#546E7A",
        tabBarLabelStyle: { fontSize: 11 },
      }}
    >
      <Tab.Screen name="Dashboard" component={AdminDashboardScreen} options={{ tabBarLabel: "📊 Dashboard", tabBarIcon: () => null }} />
    </Tab.Navigator>
  );
}

// Main Navigator
export default function AppNavigator() {
  return (
    <NavigationContainer>
      <Stack.Navigator screenOptions={{ headerShown: false }}>
        <Stack.Screen name="Login" component={LoginScreen} />
        <Stack.Screen name="MainTabs" component={MainTabs} />
        <Stack.Screen name="AdminTabs" component={AdminTabs} />
      </Stack.Navigator>
    </NavigationContainer>
  );
}
