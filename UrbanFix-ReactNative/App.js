import { NavigationContainer } from '@react-navigation/native';
import { createBottomTabNavigator } from '@react-navigation/bottom-tabs';
import { SafeAreaProvider } from 'react-native-safe-area-context';
import { StatusBar } from 'expo-status-bar';
import HomeScreen from './screens/HomeScreen';
import ComplaintsScreen from './screens/ComplaintsScreen';
import ProfileScreen from './screens/ProfileScreen';
import LiveMapScreen from './screens/LiveMapScreen';
import CreateComplaint from './screens/CreateComplaint';
import { Ionicons } from '@expo/vector-icons';
import { ThemeProvider } from './components/ThemeContext';
import { useColorScheme } from 'react-native';
import { catppuccin } from "./components/Theme";
import { AuthProvider } from './contexts/AuthContext';

const Tab = createBottomTabNavigator();

export default function App() {
  const colorScheme = useColorScheme(); // 'light' or 'dark'
  const theme = colorScheme === 'dark' ? catppuccin.dark : catppuccin.light;
  return (
//    <ThemeProvider>
    <AuthProvider>
    <SafeAreaProvider>
      <NavigationContainer>
        <Tab.Navigator
          screenOptions={({ route }) => ({
            headerShown: false,
            tabBarStyle: {
              backgroundColor: theme.base, // ✅ Set background color here
              borderTopWidth: 0,
              elevation: 5,
              //height: 40,
              shadowColor: theme.mantle,
              shadowOffset: { width: 0, height: -3 },
              },
            tabBarIcon: ({ focused, color, size }) => {
              let iconName;
              if (route.name === 'Home') {
                iconName = focused ? 'home' : 'home-outline';
              } else if (route.name === 'Complaints') {
                iconName = focused ? 'search' : 'search-outline';
              } else if (route.name === 'Profile') {
                iconName = focused ? 'person' : 'person-outline';
              }
              else if(route.name ==='Map') {
                iconName = focused ? 'map' : 'map-outline'
              }
              else if (route.name === "Report") {
                iconName = focused ? 'add' : 'add-outline';
              }
              return <Ionicons name={iconName} size={size} color={color} />;
            },
            tabBarActiveTintColor: theme.text,
            tabBarInactiveTintColor: theme.overlay0,
          })}>
          <Tab.Screen name="Home" component={HomeScreen} />
          <Tab.Screen name="Complaints" component={ComplaintsScreen} />
          <Tab.Screen name="Report" component={CreateComplaint} />
          <Tab.Screen name="Map" component={LiveMapScreen} />
          <Tab.Screen name="Profile" component={ProfileScreen} />
        </Tab.Navigator>
      </NavigationContainer>
      <StatusBar style="auto" />
    </SafeAreaProvider>
    </AuthProvider>
//    </ThemeProvider>
  );
}
