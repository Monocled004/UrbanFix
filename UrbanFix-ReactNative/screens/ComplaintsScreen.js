import React, { useEffect, useState } from 'react';
import {
  View,
  Text,
  Image,
  ScrollView,
  TouchableOpacity,
  StyleSheet,
  useColorScheme,
  ActivityIndicator,
  Alert,
  Modal,
} from 'react-native';
import { catppuccin } from '../components/Theme';
import { useAuth } from '../contexts/AuthContext';
import AuthScreen from './AuthScreen';

const SAMPLE = [
  {
    complaint_id: '1',
    title: 'Sample One',
    description: 'This is the first sample.',
    image: 'https://via.placeholder.com/300x200.png?text=Item+1',
    votes: 0,
  },
];

export default function ComplaintsScreen() {
  const colorScheme = useColorScheme(); // 'light' or 'dark'
  const theme = colorScheme === 'dark' ? catppuccin.dark : catppuccin.light;
  const { user } = useAuth();

  const [complaints, setComplaints] = useState([]);
  const [imagesMap, setImagesMap] = useState({}); // complaint_id -> image url
  const [loading, setLoading] = useState(true);
  const [showAuth, setShowAuth] = useState(false);
  const [pendingUpvote, setPendingUpvote] = useState(null); // { id, idx }

  useEffect(() => {
    let cancelled = false;
    const base = 'http://192.168.101.6:5000';
    const url = `${base}/api/complaints`;

    const load = async () => {
      setLoading(true);
      try {
        // Fetch complaints and images in parallel
        const [resComplaints, resImages] = await Promise.all([
          fetch(url, { method: 'GET' }),
          fetch(`${base}/api/images`, { method: 'GET' }).catch(() => null),
        ]);

        const data = resComplaints ? await resComplaints.json() : null;
        const imagesData = resImages ? await resImages.json() : null;

        if (cancelled) return;

        const list = data && data.complaints ? data.complaints : (Array.isArray(data) ? data : []);

        // Build images map: the /api/images endpoint returns { images: [ { complaint_id, image_path, ... } ] }
        const imgMap = {};
        if (imagesData && Array.isArray(imagesData.images)) {
          imagesData.images.forEach((mi) => {
            const id = mi.complaint_id || mi.complaintId || String(mi._id || '');
            // prefer absolute URLs, else build with base
            let urlVal = mi.image || mi.image_path || mi.media || mi.image_url || mi.media_url || mi.photo || null;
            if (urlVal && !urlVal.startsWith('http') && !urlVal.startsWith('data:')) {
              if (urlVal.startsWith('/')) urlVal = `${base}${urlVal}`;
              else urlVal = `${base}/static/images/${urlVal}`;
            }
            if (id && urlVal) imgMap[id] = urlVal;
          });
        }

        // Normalize items to expected fields and prefer images from imgMap
        const mapped = list.map((it) => {
          const id = it.complaint_id || it.id || String(it._id || '');
          return {
            complaint_id: id,
            title: it.title || (it.category ? `${it.category}` : `Complaint ${id}`),
            description: it.description || it.details || '',
            image: imgMap[id] || getImageUrl(it, base),
            votes: Number(it.votes || 0),
          };
        });

        setImagesMap(imgMap);
        setComplaints(mapped.length ? mapped : SAMPLE);
      } catch (err) {
        console.warn('Failed to fetch complaints or images', err);
        Alert.alert('Network', 'Could not load complaints. Showing sample data.');
        setComplaints(SAMPLE);
      } finally {
        if (!cancelled) setLoading(false);
      }
    };

    load();
    return () => { cancelled = true; };
  }, []);

  const getImageUrl = (item, base) => {
    // Try multiple possible fields
    const candidates = [
      item.image,
      item.image_path,
      item.media,
      item.image_url,
      item.media_url,
      item.photo,
    ];
    const val = candidates.find(Boolean);
    if (!val) return null;
    
    // If it's already an absolute URL or base64, use it as is
    if (val.startsWith('http') || val.startsWith('data:')) return val;
    
    // If it's a relative path starting with /, add the base URL
    if (val.startsWith('/')) return `http://192.168.101.6:5000${val}`;
    
    // Otherwise assume it's in the static/images folder
    return `http://192.168.101.6:5000/static/images/${val}`;
  };

  const handleUpvote = async (complaintId, index) => {
    const base = 'http://192.168.101.6:5000';
    const url = `${base}/api/complaint/${complaintId}/upvote`;
    try {
      // include credentials in case session cookie exists; if we have local user send identifier in body
      const options = { method: 'POST', headers: { 'Content-Type': 'application/json' } };
      if (user && user.id) {
        options.body = JSON.stringify({ identifier: user.id });
      } else {
        // if not logged in, show login screen
        return;
      }
      const res = await fetch(url, options);
      const data = await res.json();
      if (res.ok && data.status === 'ok') {
        // increment local vote count
        setComplaints((prev) => {
          const copy = [...prev];
          if (copy[index]) copy[index].votes = Number(copy[index].votes || 0) + 1;
          return copy;
        });
      } else if (data.status === 'already_voted') {
        Alert.alert('Vote', 'You already voted for this complaint.');
      } else if (data.error) {
        Alert.alert('Error', data.error);
      } else {
        Alert.alert('Error', 'Failed to register upvote.');
      }
    } catch (err) {
      console.warn('Upvote failed', err);
      Alert.alert('Network', 'Could not send upvote request.');
    }
  };

  const handleUpvotePress = (complaintId, index) => {
    if (user && user.id) {
      handleUpvote(complaintId, index);
    } else {
      // prompt login, then retry
      setPendingUpvote({ id: complaintId, idx: index });
      setShowAuth(true);
    }
  };

  const onAuthSuccess = (u) => {
    // hide auth modal
    setShowAuth(false);
    // retry pending upvote
    if (pendingUpvote) {
      handleUpvote(pendingUpvote.id, pendingUpvote.idx);
      setPendingUpvote(null);
    }
  };

  if (loading) {
    return (
      <View style={{flex:1, justifyContent:'center', alignItems:'center'}}>
        <ActivityIndicator size="large" color="#007bff" />
      </View>
    );
  }

  return (
    <View style={{flex:1}}>
      <Modal visible={showAuth} animationType="slide">
        <AuthScreen onAuth={(u) => onAuthSuccess(u)} />
      </Modal>
    <ScrollView contentContainerStyle={{ backgroundColor: theme.base , padding: 15,}}>
      {complaints.map((item, idx) => (
        <View key={item.complaint_id || idx} style={{
          backgroundColor: theme.surface0,
          marginBottom: 20,
          borderRadius: 10,
          elevation: 3,
          padding: 15,}}>
          {item.image ? (
            <Image source={{ uri: item.image }} style={{width: '100%', height: 200, borderRadius: 8, resizeMode: 'cover'}} />
          ) : null}
          <Text style={{
            fontSize: 18,
            fontWeight: 'bold',
            marginTop: 10,
            color: theme.subtext0,
          }}>{item.title}</Text>
          <Text style={{
            fontSize: 14,
            color: theme.subtext1,
            marginVertical: 8,
          }}>{item.description}</Text>
          <View style={{flexDirection:'row', alignItems:'center', justifyContent:'space-between'}}>
            <TouchableOpacity
              style={{
                backgroundColor: theme.blue,
                paddingVertical: 10,
                paddingHorizontal: 16,
                borderRadius: 6,
                alignItems: 'center',}}
              onPress={() => handleUpvotePress(item.complaint_id, idx)}
            >
              <Text style={{ fontWeight: '600', color: theme.base }}>Upvote</Text>
            </TouchableOpacity>
            <Text style={{ color: theme.subtext1 }}>Votes: {item.votes}</Text>
          </View>
        </View>
      ))}
    </ScrollView>
    </View>
  );
}
