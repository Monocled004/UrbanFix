import React from 'react';
import { View, Text, StyleSheet, useColorScheme, } from 'react-native';
import AuthScreen from './AuthScreen';
import { useAuth } from '../contexts/AuthContext';
import { catppuccin } from '../components/Theme';

export default function ProfileScreen() {
  const { user, setUser } = useAuth();
  
  const colorScheme = useColorScheme(); // 'light' or 'dark'
  const theme = colorScheme === 'dark' ? catppuccin.dark : catppuccin.light;

  if (!user) {
    return <AuthScreen onAuth={(u) => setUser(u)} />;
  }

  return (
    <View style={{ flex: 1, alignItems: 'center', justifyContent: 'center', backgroundColor: theme.base}}>
      <Text style={{ fontSize: 24, fontWeight: '600', marginBottom: 8, color: theme.text }}>Profile</Text>
      <Text style={{color: theme.subtext0}}>Welcome, {user.name || 'User'}!</Text>
    </View>
  );
}
