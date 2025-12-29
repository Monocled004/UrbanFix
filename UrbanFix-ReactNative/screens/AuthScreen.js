import React, { useState } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  Switch,
  StyleSheet,
  ScrollView,
  Alert,
} from 'react-native';

import { useColorScheme } from 'react-native';
import { catppuccin } from '../components/Theme';
import { useAuth } from '../contexts/AuthContext';
import { BASE_URL } from '../contexts/URL';
import RNPickerSelect from 'react-native-picker-select';

// onAuth: function(user) called when login/signup succeeds
const AuthScreen = ({ onAuth }) => {
  const [isLogin, setIsLogin] = useState(true);
  const [usePhone, setUsePhone] = useState(false);
  const [form, setForm] = useState({
    loginInput: '',
    password: '',
    confirmPassword: '',
  });
  const [userType, setUserType] = useState('citizen');
  const [mnc, setMnc] = useState('');
  const [department, setDepartment] = useState('');
  const [error, setError] = useState('');
  const [success, setSuccess] = useState('');

  const handleChange = (key, value) => {
    setForm({ ...form, [key]: value });
  };

  const { setUser } = useAuth();

  const handleSubmit = () => {
    setError('');
    setSuccess('');

    if (!form.loginInput || !form.password) {
      setError('Please fill all required fields.');
      return;
    }

    if (!isLogin && form.password !== form.confirmPassword) {
      setError('Passwords do not match.');
      return;
    }

    // call backend API for login/signup (only implementing login here)
    const base = BASE_URL;
    const url = `${base}/api/login`;
    const payload = {
      loginInput: form.loginInput,
      password: form.password,
      user: userType,
      mnc,
      department,
    };

    fetch(url, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
      credentials: 'include',
    })
      .then((res) => res.json().then((d) => ({ status: res.status, body: d })))
      .then(({ status, body }) => {
        if (status === 200 && body.success) {
          setSuccess('Logged in successfully!');
          const userObj = body.user || { id: form.loginInput, name: form.loginInput };
          try { setUser(userObj); } catch (e) {}
          if (typeof onAuth === 'function') onAuth(userObj);
        } else {
          setError(body.error || 'Login failed');
        }
      })
      .catch((err) => {
        console.warn('Login error', err);
        setError('Network error');
      });
  };

  const colorScheme = useColorScheme(); // 'light' or 'dark'
  const theme = colorScheme === 'dark' ? catppuccin.dark : catppuccin.light;
  return (
    <ScrollView contentContainerStyle={{padding: 20, flexGrow: 1, justifyContent: 'center', backgroundColor: theme.base,}}>
      <View style={{backgroundColor: theme.surface0, borderRadius: 10, padding: 25, elevation: 3,}}>
        <Text style={{fontSize: 24, fontWeight: 'bold', textAlign: 'center', marginBottom: 20, color: theme.text,}}>
          {isLogin ? '🔑 Login' : '📝 Sign Up'}
        </Text>

        <View style={{flexDirection: 'row', alignItems: 'center', marginBottom: 15,}}>
          <Switch value={usePhone} onValueChange={() => setUsePhone(!usePhone)} />
          <Text style={{marginLeft: 10, fontSize: 14, color: theme.subtext0,}}>
            {usePhone ? 'Login with Phone Number' : 'Login with Email'}
          </Text>
        </View>

        <Text style={{marginBottom:8, color: theme.subtext0}}>I am a</Text>
        <RNPickerSelect
          onValueChange={(v) => setUserType(v)}
          value={userType}
          items={[{ label: 'Citizen', value: 'citizen' }, { label: 'Employee', value: 'employee' }]}
          style={{
            inputIOS: { backgroundColor: theme.surface1, padding: 12, borderRadius: 8, marginBottom: 12, color: theme.text },
            inputAndroid: { backgroundColor: theme.surface1, padding: 12, borderRadius: 8, marginBottom: 12, color: theme.text },
          }}
        />

        {userType === 'employee' && (
          <>
            <TextInput
              style={{backgroundColor: theme.surface1, padding: 12, borderRadius: 8, marginBottom: 15, color: theme.text,}}
              placeholder="MNC name or id (work at)"
              value={mnc}
              onChangeText={setMnc}
            />
            <TextInput
              style={{backgroundColor: theme.surface1, padding: 12, borderRadius: 8, marginBottom: 15, color: theme.text,}}
              placeholder="Department"
              value={department}
              onChangeText={setDepartment}
            />
          </>
        )}

        <TextInput
          style={{backgroundColor: theme.surface1, padding: 12, borderRadius: 8, marginBottom: 15, color: theme.text,}}
          placeholder={usePhone ? 'Enter phone number' : 'Enter email'}
          keyboardType={usePhone ? 'phone-pad' : 'email-address'}
          value={form.loginInput}
          onChangeText={(text) => handleChange('loginInput', text)}
        />

        <TextInput
          style={{backgroundColor: theme.surface1, padding: 12, borderRadius: 8, marginBottom: 15, color: theme.text,}}
          placeholder="Password"
          secureTextEntry
          value={form.password}
          onChangeText={(text) => handleChange('password', text)}
        />

        {!isLogin && (
          <TextInput
            style={{backgroundColor: theme.surface1, padding: 12, borderRadius: 8, marginBottom: 15, color: theme.text,}}
            placeholder="Confirm Password"
            secureTextEntry
            value={form.confirmPassword}
            onChangeText={(text) => handleChange('confirmPassword', text)}
          />
        )}

        <TouchableOpacity style={{backgroundColor: theme.blue,
          paddingVertical: 14,
          borderRadius: 8,
          alignItems: 'center',
          marginBottom: 10,}} onPress={handleSubmit}>
          <Text style={{color: theme.base,
            fontWeight: '600',
            fontSize: 16,}}>{isLogin ? 'Login' : 'Sign Up'}</Text>
        </TouchableOpacity>

        {error ? <Text style={{color: theme.red,
    marginTop: 5,
    textAlign: 'center'}}>{error}</Text> : null}
        {success ? <Text style={styles.success}>{success}</Text> : null}

        <View style={{color: theme.green,
    marginTop: 5,
    textAlign: 'center',}}>
          <Text style={{color: theme.subtext0,}}>
            {isLogin ? "Don't have an account?" : 'Already have an account?'}
          </Text>
          <TouchableOpacity onPress={() => setIsLogin(!isLogin)}>
            <Text style={{color: theme.blue, fontWeight: '600',}}>
              {isLogin ? ' Sign Up' : ' Log In'}
            </Text>
          </TouchableOpacity>
        </View>
      </View>
    </ScrollView>
  );
};

export default AuthScreen;
