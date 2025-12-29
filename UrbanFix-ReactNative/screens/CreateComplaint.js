import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  TextInput,
  TouchableOpacity,
  StyleSheet,
  ScrollView,
  Image,
  Alert,
  useColorScheme,
  Modal,
} from 'react-native';
import { catppuccin } from "../components/Theme";
import * as ImagePicker from 'expo-image-picker';
import * as Location from 'expo-location';
import RNPickerSelect from 'react-native-picker-select';
import AuthScreen from './AuthScreen';
import { useAuth } from '../contexts/AuthContext';
import { BASE_URL } from '../contexts/URL';

export default function CreateComplaint({ user: propUser }) {

  const colorScheme = useColorScheme(); // 'light' or 'dark'
  const theme = colorScheme === 'dark' ? catppuccin.dark : catppuccin.light;

  // use global auth; fall back to propUser if present
  const { user, setUser } = useAuth();
  // if parent passed a user prop and global user is empty, seed it
  if (!user && propUser) {
    setUser(propUser);
  }

  const [reportForm, setReportForm] = useState({
    category: '',
    description: '',
    media: null,
    latitude: '',
    longitude: '',
  });

  const categories = [
    { label: 'Garbage', value: 'garbage' },
    { label: 'Open/Damaged Manholes', value: 'manholes' },
    { label: 'Potholes', value: 'potholes' },
    { label: 'Exposed Wires', value: 'wires' },
    { label: 'Damaged Streetlight', value: 'streetlight' },
    { label: 'Sewage Issue', value: 'sewage' },
  ];

  useEffect(() => {
    (async () => {
      const { status } = await Location.requestForegroundPermissionsAsync();
      if (status !== 'granted') {
        Alert.alert('Permission Denied', 'Location access is required.');
        return;
      }
      const location = await Location.getCurrentPositionAsync({});
      setReportForm((f) => ({
        ...f,
        latitude: location.coords.latitude,
        longitude: location.coords.longitude,
      }));
    })();
  }, []);

  // Modal state for photo selection
  const [photoModalVisible, setPhotoModalVisible] = useState(false);

  const handleAttachPhoto = () => {
    setPhotoModalVisible(true);
  };

  const handlePickFromGallery = async () => {
    setPhotoModalVisible(false);
    const permission = await ImagePicker.requestMediaLibraryPermissionsAsync();
    if (!permission.granted) {
      Alert.alert('Permission Denied', 'Gallery access is required.');
      return;
    }
    const result = await ImagePicker.launchImageLibraryAsync({
      mediaTypes: ImagePicker.MediaTypeOptions.Images,
      allowsEditing: true,
      quality: 1,
    });
    if (!result.canceled && result.assets && result.assets.length > 0) {
      setReportForm((f) => ({ ...f, media: result.assets[0] }));
    }
  };

  const handleTakePhoto = async () => {
    setPhotoModalVisible(false);
    const permission = await ImagePicker.requestCameraPermissionsAsync();
    if (!permission.granted) {
      Alert.alert('Permission Denied', 'Camera access is required.');
      return;
    }
    const result = await ImagePicker.launchCameraAsync({
      mediaTypes: ImagePicker.MediaTypeOptions.Images,
      allowsEditing: true,
      quality: 1,
    });
    if (!result.canceled && result.assets && result.assets.length > 0) {
      setReportForm((f) => ({ ...f, media: result.assets[0] }));
    }
  };

  const handleSubmit = async () => {
    if (!reportForm.category) {
      Alert.alert('Missing Category', 'Please select a hazard category.');
      return;
    }
    if (!reportForm.media || !reportForm.media.uri) {
      Alert.alert('Missing Image', 'Please attach a photo before submitting.');
      return;
    }

    const formData = new FormData();
    formData.append('category', reportForm.category);
    formData.append('description', reportForm.description);
    if (reportForm.latitude && reportForm.longitude) {
      formData.append('location', `${reportForm.latitude},${reportForm.longitude}`);
    }
    // Always require image
    let imageUri = reportForm.media.uri;
    if (imageUri && !imageUri.startsWith('file://')) {
      imageUri = imageUri.startsWith('http') ? imageUri : `file://${imageUri}`;
    }
    const uriParts = imageUri.split('.');
    let fileType = uriParts[uriParts.length - 1].toLowerCase();
    if (fileType === 'jpg') fileType = 'jpeg';
    const mimeType = fileType && fileType.match(/^(jpeg|png|gif|webp)$/) ? `image/${fileType}` : 'image/jpeg';
    const time = Date.now();
    const filename = `media_${time}.${fileType || 'jpg'}`;
    formData.append('media', {
      uri: imageUri,
      name: filename,
      type: mimeType,
    });

    try {
      const res = await fetch(`${BASE_URL}/api/complaints`, {
        method: 'POST',
        body: formData,
        credentials: 'include',
      });
      const data = await res.json();
      if (data && data.success) {
        Alert.alert('Success', 'Complaint submitted successfully!');
        setReportForm({
          category: '',
          description: '',
          media: null,
          latitude: reportForm.latitude,
          longitude: reportForm.longitude,
        });
      } else {
        const errorMsg = (data && data.error) ? String(data.error) : 'Failed to submit complaint';
        if (errorMsg.toLowerCase().includes('pincode') || errorMsg.toLowerCase().includes('unable to determine')) {
          Alert.alert(
            'Location issue',
            'Could not determine postal code from your GPS coordinates. Try moving to an open area with a better GPS signal or enter the location manually (use device location settings).',
          );
        } else {
          Alert.alert('Error', errorMsg);
        }
      }
    } catch {
      Alert.alert('Network Error', 'Unable to contact server. Check your connection and try again.');
    }
  };
  // if not authenticated, show AuthScreen and set global user when authenticated
  if (!user) {
    return <AuthScreen onAuth={(u) => setUser(u)} />;
  }

  return (
    <ScrollView contentContainerStyle={{padding: 20,
                                        flexGrow: 1,
                                        backgroundColor: theme.base}}>

      <Text style={{fontSize: 24,
                    fontWeight: 'bold',
                    marginBottom: 25,
                    marginTop: 25,
                    textAlign: 'center',
                    color: theme.text}}>📢 Report Complaint</Text>

      <Text style={[styles.label, {color: theme.subtext0,}]}>Report Category</Text>
      <RNPickerSelect
        onValueChange={(value) =>
          setReportForm({ ...reportForm, category: value })
        }
        items={categories}
        value={reportForm.category}
        placeholder={{ label: 'Select Category', value: null }}
        style={{
          inputIOS: {
            backgroundColor: theme.surface0,
            padding: 12,
            borderRadius: 8,
            borderWidth: 1,
            borderColor: theme.surface0,
            marginBottom: 20,
            fontSize: 16,
            color: theme.text,
          },
          inputAndroid: {
            backgroundColor: theme.surface0,
            padding: 12,
            borderRadius: 8,
            borderWidth: 1,
            borderColor: theme.surface0,
            marginBottom: 20,
            fontSize: 16,
            color: theme.text,
          },}}
      />

      {reportForm.media?.uri && (
        <Image
          source={{ uri: reportForm.media.uri }}
          style={styles.imagePreview}
        />
      )}

      <Text style={[styles.label, {color: theme.text}]}>Description (optional)</Text>
      <TextInput
        style={[styles.input, styles.textArea, {padding: 12,
                                                 backgroundColor: theme.surface0,
                                                 borderRadius: 8,
                                                 borderWidth: 1,
                                                 height: 100,
                                                 color: theme.subtext1,
                                                 textAlignVertical: 'top',
                                                 borderColor: '#ddd',
                                                 marginBottom: 20,}]}
        placeholder="Describe the issue..."
        multiline
        numberOfLines={4}
        value={reportForm.description}
        onChangeText={(text) =>
          setReportForm({ ...reportForm, description: text })
        }
      />

      <TouchableOpacity
        style={{
          paddingVertical: 14,
          borderRadius: 8,
          alignItems: 'center',
          marginBottom: 15,
          backgroundColor: theme.overlay0,
        }}
        onPress={handleAttachPhoto}
      >
        <Text style={{ color: '#fff', fontWeight: '600', fontSize: 16 }}>
          � Attach Photo
        </Text>
      </TouchableOpacity>

      <Modal
        visible={photoModalVisible}
        transparent
        animationType="fade"
        onRequestClose={() => setPhotoModalVisible(false)}
      >
        <View style={{ flex: 1, justifyContent: 'center', alignItems: 'center', backgroundColor: 'rgba(0,0,0,0.4)' }}>
          <View style={{ backgroundColor: theme.base, padding: 24, borderRadius: 12, width: 280 }}>
            <Text style={{ fontSize: 18, fontWeight: 'bold', marginBottom: 18, textAlign: 'center', color: theme.text }}>
              Select Photo Source
            </Text>
            <TouchableOpacity
              style={{ paddingVertical: 12, borderRadius: 8, alignItems: 'center', backgroundColor: theme.green, marginBottom: 12 }}
              onPress={handleTakePhoto}
            >
              <Text style={{ color: theme.base, fontWeight: '600', fontSize: 16 }}>📸 Take Photo</Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={{ paddingVertical: 12, borderRadius: 8, alignItems: 'center', backgroundColor: theme.overlay0 }}
              onPress={handlePickFromGallery}
            >
              <Text style={{ color: '#fff', fontWeight: '600', fontSize: 16 }}>🖼️ Choose from Gallery</Text>
            </TouchableOpacity>
            <TouchableOpacity
              style={{ marginTop: 16, alignItems: 'center' }}
              onPress={() => setPhotoModalVisible(false)}
            >
              <Text style={{ color: theme.red, fontWeight: '600', fontSize: 15 }}>Cancel</Text>
            </TouchableOpacity>
          </View>
        </View>
      </Modal>

      <Text style={{fontSize: 14,
                    color: '#555',
                    marginBottom: 20,
                    textAlign: 'center',}}>
        {reportForm.latitude && reportForm.longitude
         ? `Location: ${reportForm.latitude}, ${reportForm.longitude}`
         : 'Fetching location...'}
      </Text>

      <TouchableOpacity style={{backgroundColor: theme.green,
                                paddingVertical: 14,
                                borderRadius: 8,
                                alignItems: 'center',}} onPress={handleSubmit}>
        <Text style={{color: theme.base,
                      fontWeight: '600',
                      fontSize: 16,}}>Submit Complaint</Text>
      </TouchableOpacity>
    </ScrollView>
  );
}

const styles = StyleSheet.create({
  container: {
  },
  title: {
    fontSize: 24,
    fontWeight: 'bold',
    marginBottom: 25,
    textAlign: 'center',
  },
  label: {
    fontSize: 16,
    marginBottom: 8,
    fontWeight: '500',
  },
  input: {
    padding: 12,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#ddd',
    marginBottom: 20,
  },
  textArea: {
    height: 100,
    textAlignVertical: 'top',
  },
  mediaButton: {
    paddingVertical: 12,
    borderRadius: 8,
    alignItems: 'center',
    marginBottom: 15,
  },
  mediaButtonText: {
    color: '#fff',
    fontWeight: '600',
  },
  imagePreview: {
    width: '100%',
    height: 200,
    borderRadius: 10,
    marginBottom: 15,
  },
  locationText: {
    fontSize: 14,
    color: '#555',
    marginBottom: 20,
    textAlign: 'center',
  },
  submitButton: {
    backgroundColor: '#28a745',
    paddingVertical: 14,
    borderRadius: 8,
    alignItems: 'center',
  },
  submitButtonText: {
    color: '#fff',
    fontWeight: '600',
    fontSize: 16,
  },
});

const pickerSelectStyles = {
  inputIOS: {
    backgroundColor: '#fff',
    padding: 12,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#ddd',
    marginBottom: 20,
    fontSize: 16,
  },
  inputAndroid: {
    backgroundColor: '#fff',
    padding: 12,
    borderRadius: 8,
    borderWidth: 1,
    borderColor: '#ddd',
    marginBottom: 20,
    fontSize: 16,
  },
};
