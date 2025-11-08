import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  StyleSheet,
  ScrollView,
  Dimensions,
  Linking,
  TouchableOpacity,
  useColorScheme,
  ActivityIndicator,
  Alert,
} from 'react-native';
import { catppuccin } from "../components/Theme";
//import { useTheme } from '../components/ThemeContext';
import BlendedColors, { addAlphaToHex } from '../components/BlendedColors';
import { LinearGradient } from 'expo-linear-gradient';

// placeholder until data loads
const DEFAULT_CARDS = [
  { id: '1', title: 'Total\nComplaints', value: 0 },
  { id: '2', title: 'Resolved\nComplaints', value: 0 },
  { id: '3', title: 'Pending\nComplaints', value: 0 },
  { id: '4', title: 'Total\nVotes', value: 0 },
];

const numColumns = 2;
const CARD_WIDTH = Dimensions.get('window').width / numColumns - 40;
const FLASHCARD_HEIGHT = Dimensions.get('window').height * 0.8;

// Emergency Services Component
const EmergencyServices = () => {
  const emergencyNumbers = [
    { id: '1', label: 'Police', number: '100', color: 'blue' },
    { id: '2', label: 'Ambulance', number: '102', color: 'red' },
    { id: '3', label: 'Fire Brigade', number: '101', color: 'peach' },
    { id: '4', label: 'Disaster Management', number: '108', color: 'mauve' },
  ];
  const handleCall = (number) => {
    Linking.openURL(`tel:${number}`);
  };
  const colorScheme = useColorScheme(); // 'light' or 'dark'
  const theme = colorScheme === 'dark' ? catppuccin.dark : catppuccin.light;
  return (
      <View style={[styles.emergencyContainer, { backgroundColor: theme.base }]}>
      <Text style={[styles.sectionTitle, { color: theme.text }]}>
      Emergency Services
    </Text>
      {emergencyNumbers.map((service) => (
          <TouchableOpacity
        key={service.id}
        style={[styles.emergencyButton, {backgroundColor: theme[service.color]}]}
        onPress={() => handleCall(service.number)}>
          <Text style={styles.buttonText}>{service.label}</Text>
          </TouchableOpacity>
      ))}
    </View>
  );
};

export default function HomeScreen() {
  const colorScheme = useColorScheme(); // 'light' or 'dark'
  const theme = colorScheme === 'dark' ? catppuccin.dark : catppuccin.light;
  //const { themeGradients } = BlendedColors();
  const [cards, setCards] = useState(DEFAULT_CARDS);
  const [loading, setLoading] = useState(true);
  const [topComplaint, setTopComplaint] = useState(null);

  useEffect(() => {
    const base = 'http://192.168.101.6:5000';
    const statsUrl = `${base}/api/stats`;
    const topUrl = `${base}/api/top_complaint`;

    let cancelled = false;

    const load = async () => {
      setLoading(true);
      try {
        console.log('Fetching data from:', statsUrl, topUrl);
        const [sRes, tRes] = await Promise.all([
          fetch(statsUrl),
          fetch(topUrl),
        ]);
        
        if (!sRes.ok || !tRes.ok) {
          throw new Error(`HTTP error! Stats: ${sRes.status}, Top: ${tRes.status}`);
        }
        
        const sData = await sRes.json();
        const tData = await tRes.json();
        
        console.log('Received stats data:', sData);
        console.log('Received top complaint data:', tData);

        if (cancelled) return;

        if (sData && !sData.error) {
          setCards([
            { id: '1', title: 'Total\nComplaints', value: Number(sData.total_complaints || 0) },
            { id: '2', title: 'Resolved\nComplaints', value: Number(sData.resolved_complaints || 0) },
            { id: '3', title: 'Pending\nComplaints', value: Number(sData.pending_complaints || 0) },
            { id: '4', title: 'Total\nVotes', value: Number(sData.total_votes || 0) },
          ]);
        } else {
          console.warn('stats error', sData && sData.error);
        }

        if (tData && !tData.error && tData.complaint) {
          setTopComplaint(tData.complaint);
        } else {
          console.warn('top complaint error', tData && tData.error);
          setTopComplaint(null);
        }
      } catch (err) {
        console.warn('Error fetching home data', err);
        Alert.alert('Network', 'Could not fetch home data.');
      } finally {
        if (!cancelled) setLoading(false);
      }
    };

    load();
    return () => { cancelled = true; };
  }, []);

  return (
    <ScrollView style={{ backgroundColor: theme.base }}>
      <View style={[styles.container, { backgroundColor: theme.base }]}>
        <Text style={{ fontSize: 30, color: theme.text }}>Welcome to UrbanFix</Text>

        <View style={[styles.flashcardSection, { backgroundColor: theme.base }]}>
          {loading ? (
            <ActivityIndicator size="large" color="#007bff" />
          ) : (
            cards.map((item) => (
              <View key={item.id} style={[styles.card, { backgroundColor: theme.surface0 }]}>
                <Text style={[styles.cardTitle, { color: theme.subtext0 }]}>{item.title}</Text>
                <Text style={[styles.cardNumber, { color: theme.subtext1 }]}>{item.value}</Text>
              </View>
            ))
          )}

          {/* Wide top complaint card spanning two columns */}
          <View style={[styles.card, {backgroundColor: theme.surface0, height: 250, width: CARD_WIDTH * 2 + 40}]}>
            <Text style={[styles.cardTitle, { color: theme.subtext0 }]}>Highest Voted Complaint</Text>
            {loading ? (
              <ActivityIndicator />
            ) : topComplaint ? (
              <View>
                <Text style={[styles.cardDescription, { color: theme.text }]}>ID: {topComplaint.complaint_id}</Text>
                <Text style={[styles.cardDescription, { color: theme.subtext1 }]}>{topComplaint.description || 'No description'}</Text>
                <Text style={[styles.cardDescription, { color: theme.subtext1 }]}>Votes: {topComplaint.votes || 0} • Resolved: {topComplaint.resolved ? 'Yes' : 'No'}</Text>
              </View>
            ) : (
              <Text style={[styles.topCardLabel, { color: theme.subtext1 }]}>No complaints yet</Text>
            )}
          </View>
        </View>
      </View>

      <EmergencyServices />
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
    flex: 1,
    padding: 0,
    margin: 10,
    alignItems: 'center', // Center everything horizontally
    marginTop: 50,
  },
  flashcardSection: {
    height: FLASHCARD_HEIGHT,
    justifyContent: 'space-between',
    alignItems: 'center',
    marginHorizontal: 10,
    marginVertical: 0,
    flexDirection: 'row',
    flexWrap: 'wrap',
    //justifyContent: 'space-between', // Center cards in each row
  },
  card: {
    margin: Dimensions.get('window').width * 0.05,
    marginHorizontal: 0,
    padding: Dimensions.get('window').width * 0.05,
    borderRadius: 10,
    width: CARD_WIDTH, // 40% of screen width
    elevation: 3,
    height: 150,
  },
  cardTitle: {
    fontSize: 16,
    fontWeight: 'bold',
  },
  cardNumber: {
    marginTop: 10,
    fontSize: 40,
  },
  cardDescription: {
    marginTop: 10,
    fontSize: 20,
  },
  emergencyContainer: {
    marginTop: 30,
    paddingHorizontal: 10,
  },
  sectionTitle: {
    fontSize: 20,
    fontWeight: 'bold',
    marginBottom: 15,
  },
  emergencyButton: {
    padding: 15,
    borderRadius: 8,
    marginBottom: 10,
    alignItems: 'center',
  },
  buttonText: {
    color: '#fff',
    fontSize: 16,
    fontWeight: '600',
  },
});
