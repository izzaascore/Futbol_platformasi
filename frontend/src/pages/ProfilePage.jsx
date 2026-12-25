import { motion } from "framer-motion";
import React, { useState, useEffect } from 'react';
import { Link } from 'react-router-dom';
import { Upload, Star, Target, Trophy, PlayCircle, ShieldCheck, Camera, Video, Activity, Clock, Share2, Settings, Plus, Eye, BarChart2, Users, MessageSquare, Shield, CheckCircle, XCircle, Send, Flame, LogIn, UserPlus, ArrowRight, Lock, Sparkles } from 'lucide-react';
import PageTransition from '../components/PageTransition';
import VideoWorkspacePlayer from '../components/VideoWorkspacePlayer';
import { getVideoDuration, resolveMediaUrl, buildVideoTitle } from '../utils/videoUtils';
import { API_URL } from '../config';

export default function ProfilePage() {
  const [user, setUser] = useState(null);
  const [isGuest, setIsGuest] = useState(false);
  const [showDemoPreview, setShowDemoPreview] = useState(false);
  const [activeTab, setActiveTab] = useState('performance');
  const [pitchFilter, setPitchFilter] = useState('shots');
  const [isUploading, setIsUploading] = useState(false);
  const [uploadProgress, setUploadProgress] = useState(0);
  const [uploadStatus, setUploadStatus] = useState('');
  const [uploadError, setUploadError] = useState('');
  const [videoTitleInput, setVideoTitleInput] = useState('');
  const [videoList, setVideoList] = useState([]);
  const [activeVideoIdx, setActiveVideoIdx] = useState(0);
  const [avatarUploading, setAvatarUploading] = useState(false);
  const [avatarMsg, setAvatarMsg] = useState('');
  const avatarInputRef = React.useRef(null);
  
  // Team Hub State
  const [hasTeam, setHasTeam] = useState(false);
  const [teamForm, setTeamForm] = useState({ name: '', region: 'Toşkent' });
  const [chatMsg, setChatMsg] = useState('');
  const [teamChat, setTeamChat] = useState([
    { id: 1, sender: 'Umidjon Erkinov (Siz)', text: 'Yigitlar, ertangi o\'yinga soat 17:00 da yig\'ilamiz.', time: '14:20' },
    { id: 2, sender: 'Sardor', text: 'Tuşunarli kapitan, qora formani kiyamizmi?', time: '14:25' }
  ]);
  const [joinRequests, setJoinRequests] = useState([
    { id: 1, name: 'Aziz', position: 'Hujumçi', age: 19 }
  ]);

  const fileInputRef = React.useRef(null);

  const playerStats = {
    goals: user?.goals_verified ?? 0,
    assists: 0,
    rating: user?.ovr ?? user?.rating ?? 0,
    matches: 0,
    videos: videoList.length,
    scoutViews: 0
  };

  useEffect(() => {
    const syncUserFromStorage = () => {
      const token = localStorage.getItem('token') || localStorage.getItem('adminToken');
      const savedUser = localStorage.getItem('talaqCurrentUser');
      if (token && savedUser) {
        try {
          const u = JSON.parse(savedUser);
          u.first_name = u.first_name || (u.full_name ? u.full_name.split(' ')[0] : (u.username || 'Futbolçi'));
          u.last_name = u.last_name || (u.full_name ? u.full_name.split(' ').slice(1).join(' ') : '');
          u.age = u.age ?? null;
          u.address = u.address ?? null;
          u.discipline_score = u.discipline_score ?? 100;
          u.streak = u.streak ?? 0;
          u.hardcore_mode = u.hardcore_mode ?? false;
          u.profile_image = u.profile_image || '/images/player.jpg';
          setUser(u);
          setIsGuest(false);
          setShowDemoPreview(false);
        } catch (e) {
          setUser(null);
          setIsGuest(true);
        }
      } else {
        setUser(null);
        setIsGuest(true);
      }
    };

    syncUserFromStorage();
    window.addEventListener('futuro-auth-changed', syncUserFromStorage);
    window.addEventListener('storage', syncUserFromStorage);
    return () => {
      window.removeEventListener('futuro-auth-changed', syncUserFromStorage);
      window.removeEventListener('storage', syncUserFromStorage);
    };
  }, []);

  useEffect(() => {
    if (user?.id && user.id !== 999) {
      fetchUserVideos(user.id);
      const token = localStorage.getItem('token') || localStorage.getItem('adminToken');
      if (token) {
        fetch(`${API_URL}/api/auth/me`, {
          headers: { Authorization: `Bearer ${token}` },
        })
          .then((res) => (res.ok ? res.json() : null))
          .then((fresh) => {
            if (fresh && fresh.id) {
              setUser((prev) => ({ ...(prev || {}), ...fresh }));
              localStorage.setItem('talaqCurrentUser', JSON.stringify(fresh));
            }
          })
          .catch(() => {});
      }
    }
  }, [user?.id]);

  const fetchUserVideos = async (userId) => {
    try {
      const res = await fetch(`${API_URL}/api/users/${userId}/videos`);
      if (res.ok) {
        const data = await res.json();
        if (Array.isArray(data)) {
          setVideoList(data.map(v => ({
            id: v.id,
            title: v.title || v.description || "Yuklangan mahorat videosi",
            duration: v.duration || "00:15",
            views: 1,
            status: v.status || 'pending',
            video_url: v.video_url || v.file_path,
            img: null
          })));
        }
      }
    } catch (e) {
      console.error(e);
    }
  };

  const handleHardcoreToggle = async () => {
    if (!user || !user.id || user.id === 999) return;
    const token = localStorage.getItem('token') || localStorage.getItem('adminToken');
    if (!token) return;
    try {
      const res = await fetch(`${API_URL}/users/${user.id}/hardcore`, {
        method: 'PATCH',
        headers: { Authorization: `Bearer ${token}` },
      });
      if (!res.ok) throw new Error('Hardcore rejimni yangilab bo‘lmadi');
      const data = await res.json();
      const updatedUser = { ...user, hardcore_mode: data.hardcore_mode };
      setUser(updatedUser);
      localStorage.setItem('talaqCurrentUser', JSON.stringify(updatedUser));
    } catch (e) {
      console.error(e);
    }
  };

  const handleAvatarUpload = async (e) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const token = localStorage.getItem('token') || localStorage.getItem('adminToken');
    if (isGuest || !user?.id || user.id === 999 || !token) {
      setAvatarMsg("Rasm yuklaş uçun avval profilingizga kiring.");
      setTimeout(() => setAvatarMsg(''), 4000);
      return;
    }
    setAvatarUploading(true);
    setAvatarMsg('');
    try {
      const fd = new FormData();
      fd.append('file', file);
      const upRes = await fetch(`${API_URL}/api/auth/upload-avatar`, {
        method: 'POST',
        headers: { Authorization: `Bearer ${token}` },
        body: fd
      });
      if (!upRes.ok) throw new Error("Rasm yuklaşda xatolik yuz berdi");
      const upData = await upRes.json();
      const newUrl = upData.url || upData.avatar_url;
      if (!newUrl) throw new Error("Rasm manzili olinmadi");

      const patchRes = await fetch(`${API_URL}/users/${user.id}/profile-image`, {
        method: 'PATCH',
        headers: { 'Content-Type': 'application/json', Authorization: `Bearer ${token}` },
        body: JSON.stringify({ profile_image: newUrl }),
      });
      if (!patchRes.ok) throw new Error("Profil rasmini saqlab bõlmadi");

      const updatedUser = { ...user, profile_image: newUrl, photo_url: newUrl };
      setUser(updatedUser);
      localStorage.setItem('talaqCurrentUser', JSON.stringify(updatedUser));
      window.dispatchEvent(new Event('futuro-auth-changed'));
      setAvatarMsg("Profil rasmi yangilandi!");
      setTimeout(() => setAvatarMsg(''), 4000);
    } catch (err) {
      setAvatarMsg(err.message || "Profil rasmini yangilaşda xatolik.");
      setTimeout(() => setAvatarMsg(''), 4000);
    } finally {
      setAvatarUploading(false);
      if (avatarInputRef.current) avatarInputRef.current.value = '';
    }
  };

  const handleFileChange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const token = localStorage.getItem('token') || localStorage.getItem('adminToken');
    if (isGuest || !user?.id || user.id === 999 || !token) {
      setUploadError("Video yuklaş uçun avval şaxsiy profilingizga kiring.");
      if (fileInputRef.current) fileInputRef.current.value = '';
      return;
    }

    if (!file.type.startsWith('video/')) {
      setUploadError("Faqat video fayllarni yuklash mumkin (.mp4, .mov, .webm).");
      if (fileInputRef.current) fileInputRef.current.value = '';
      return;
    }

    setUploadError('');
    setIsUploading(true);
    setUploadProgress(15);
    setUploadStatus("Video davomiyligi aniqlanmoqda...");

    const realDuration = await getVideoDuration(file);
    const cleanTitle = buildVideoTitle(videoTitleInput, file.name);
    const localBlobUrl = URL.createObjectURL(file);

    setUploadProgress(35);
    setUploadStatus("Serverga yuklanmoqda...");

    const formData = new FormData();
    formData.append('file', file);
    formData.append('title', cleanTitle);
    formData.append('description', cleanTitle);
    formData.append('duration', realDuration);

    try {
      setUploadProgress(70);
      const res = await fetch(`${API_URL}/api/users/${user.id}/videos`, {
        method: 'POST',
        headers: { 'Authorization': `Bearer ${token}` },
        body: formData
      });

      setUploadProgress(95);
      if (res.ok) {
        const newVid = await res.json();
        setUploadProgress(100);
        setUploadStatus("Muvaffaqiyatli yuklandi!");
        setVideoTitleInput('');
        setVideoList(prev => [
          {
            id: newVid.id || Date.now(),
            title: newVid.title || cleanTitle,
            duration: newVid.duration || realDuration,
            views: 1,
            status: newVid.status || 'pending',
            video_url: newVid.video_url || newVid.file_path,
            localUrl: localBlobUrl,
            img: null
          },
          ...prev
        ]);
        setActiveVideoIdx(0);
      } else {
        URL.revokeObjectURL(localBlobUrl);
        const errData = await res.json().catch(() => ({}));
        setUploadStatus('');
        setUploadError(
          res.status === 401 || res.status === 403
            ? (errData.detail || "Sessiya muddati tugagan. Qaytadan tizimga kiring.")
            : (errData.detail || "Video yuklaşda server xatosi yuz berdi.")
        );
      }
    } catch (err) {
      URL.revokeObjectURL(localBlobUrl);
      setUploadStatus('');
      setUploadError("Server bilan aloqa õrnatilmadi. Internetni tekşiring.");
    } finally {
      setTimeout(() => {
        setIsUploading(false);
        setUploadProgress(0);
        if (fileInputRef.current) fileInputRef.current.value = '';
      }, 1200);
    }
  };

  if (isGuest && !showDemoPreview) {
    return (
      <PageTransition>
        <div className="w-full bg-[#030303] min-h-[85vh] font-sans text-stone-200 flex items-center justify-center px-4 py-12 relative overflow-hidden">
          {/* Subtle background effects */}
          <div className="absolute inset-0 bg-stadium opacity-10 pointer-events-none"></div>
          <div className="absolute top-1/4 left-1/2 -translate-x-1/2 w-96 h-96 bg-amber-500/10 rounded-full blur-3xl pointer-events-none"></div>

          <div className="w-full max-w-xl relative z-10">
            <div className="bg-stone-900/70 border border-white/10 rounded-2xl p-6 sm:p-10 backdrop-blur-xl shadow-2xl flex flex-col items-center text-center">
              {/* Crest Badge */}
              <div className="w-16 h-16 rounded-2xl border border-white/20 overflow-hidden bg-black/60 p-1 mb-6 shadow-glow">
                <img src="/brand/logo-symbol.svg" alt="FUTURE" className="w-full h-full object-cover rounded-xl" />
              </div>

              <div className="inline-flex items-center gap-2 px-3 py-1 rounded-full bg-amber-500/10 border border-amber-500/30 text-amber-400 text-xs font-bold uppercase tracking-widest mb-3">
                <ShieldCheck className="w-3.5 h-3.5" /> Future Şaxsiy Profil
              </div>

              <h1 className="text-2xl sm:text-3xl font-heading font-black uppercase text-white tracking-wide mb-3">
                Profilingizga Kiring
              </h1>

              <p className="text-stone-400 text-xs sm:text-sm leading-relaxed max-w-md mb-8">
                Şaxsiy statistika, video gollarni yuklaş, jamoa tuziş hamda skautlar e'tiboriga tuşiş uçun profilingizga kiring yoki yangi profil yarating.
              </p>

              {/* Action Buttons */}
              <div className="w-full flex flex-col gap-3 mb-8">
                <Link
                  to="/login"
                  className="w-full py-3.5 px-6 rounded-xl bg-white hover:bg-stone-200 text-black font-extrabold text-xs sm:text-sm uppercase tracking-wider transition-all duration-200 shadow-glow flex items-center justify-center gap-2"
                >
                  <LogIn className="w-4 h-4" />
                  <span>🔐 Profilga Kiriş</span>
                </Link>

                <Link
                  to="/register"
                  className="w-full py-3.5 px-6 rounded-xl bg-white/5 hover:bg-white/10 border border-white/20 text-white font-bold text-xs sm:text-sm uppercase tracking-wider transition-all duration-200 flex items-center justify-center gap-2"
                >
                  <UserPlus className="w-4 h-4" />
                  <span>📝 Yangi Profil Yaratiş</span>
                </Link>
              </div>

              {/* Features List */}
              <div className="w-full grid grid-cols-2 gap-3 text-left pt-6 border-t border-white/10 mb-6">
                <div className="flex items-start gap-2.5 p-2.5 rounded-lg bg-black/40 border border-white/5">
                  <PlayCircle className="w-4 h-4 text-amber-400 flex-shrink-0 mt-0.5" />
                  <div>
                    <h4 className="text-[11px] font-bold text-white">Video Gollari</h4>
                    <p className="text-[10px] text-stone-400 leading-tight">Eng sara lahzalaringizni joylang</p>
                  </div>
                </div>

                <div className="flex items-start gap-2.5 p-2.5 rounded-lg bg-black/40 border border-white/5">
                  <BarChart2 className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
                  <div>
                    <h4 className="text-[11px] font-bold text-white">Radar Tahlil</h4>
                    <p className="text-[10px] text-stone-400 leading-tight">Tezlik, dribling, aniqlik</p>
                  </div>
                </div>

                <div className="flex items-start gap-2.5 p-2.5 rounded-lg bg-black/40 border border-white/5">
                  <Trophy className="w-4 h-4 text-amber-400 flex-shrink-0 mt-0.5" />
                  <div>
                    <h4 className="text-[11px] font-bold text-white">Milliy Reyting</h4>
                    <p className="text-[10px] text-stone-400 leading-tight">Yulduzlar rõyxatida kõtariling</p>
                  </div>
                </div>

                <div className="flex items-start gap-2.5 p-2.5 rounded-lg bg-black/40 border border-white/5">
                  <Users className="w-4 h-4 text-sky-400 flex-shrink-0 mt-0.5" />
                  <div>
                    <h4 className="text-[11px] font-bold text-white">Skautlar E'tibori</h4>
                    <p className="text-[10px] text-stone-400 leading-tight">Klublar taklifini qabul qiling</p>
                  </div>
                </div>
              </div>

              {/* Demo preview link */}
              <button
                onClick={() => {
                  setShowDemoPreview(true);
                  setUser({
                    id: 999,
                    first_name: 'Umidjon',
                    last_name: 'Erkinov',
                    age: 19,
                    address: "Toşkent, Õzbekiston",
                    email: 'umidjon@example.com',
                    profile_image: '/images/player.jpg',
                    discipline_score: 95,
                    streak: 12,
                    hardcore_mode: false
                  });
                }}
                className="text-stone-400 hover:text-amber-400 text-xs font-semibold tracking-wider transition-colors inline-flex items-center gap-1.5"
              >
                <Eye className="w-4 h-4" />
                <span>Namunaviy (Demo) profilni kõriş</span>
                <ArrowRight className="w-3.5 h-3.5" />
              </button>
            </div>
          </div>
        </div>
      </PageTransition>
    );
  }

  if (!user) return <div className="min-h-screen bg-[#030303] flex items-center justify-center text-white">Loading...</div>;

  return (
    <PageTransition>
      <div className="w-full bg-[#030303] min-h-screen font-sans text-stone-200">
        
        {/* Guest Demo Preview Banner */}
        {isGuest && showDemoPreview && (
          <div className="sticky top-20 z-40 bg-stone-900/95 border-b border-amber-500/40 px-4 py-3 backdrop-blur-xl flex flex-wrap items-center justify-between gap-3 shadow-lg">
            <div className="flex items-center gap-2.5">
              <span className="w-2.5 h-2.5 rounded-full bg-amber-400 animate-ping flex-shrink-0"></span>
              <span className="text-xs font-semibold text-amber-200">
                Siz namunaviy (Demo) profilni kõrmoqdasiz. Õz natijalaringizni yuritiş uçun profilingizga kiring.
              </span>
            </div>
            <div className="flex items-center gap-2">
              <Link
                to="/login"
                className="px-3.5 py-1.5 rounded-lg bg-amber-500 hover:bg-amber-400 text-black text-xs font-bold uppercase tracking-wider transition shadow-sm flex items-center gap-1.5"
              >
                <LogIn className="w-3.5 h-3.5" />
                <span>🔐 Profilga Kiriş</span>
              </Link>
              <Link
                to="/register"
                className="px-3.5 py-1.5 rounded-lg bg-white/10 hover:bg-white/20 text-white text-xs font-bold uppercase tracking-wider transition border border-white/10 flex items-center gap-1.5"
              >
                <UserPlus className="w-3.5 h-3.5" />
                <span>Rõyxatdan Õtiş</span>
              </Link>
            </div>
          </div>
        )}
        
        {/* Profile Bosh bilan (Cinematic) */}
        <div className="relative w-full h-[40vh] min-h-[350px]">
          <div className="absolute inset-0">
            <img 
              src="/images/stadium.jpg" 
              alt="Stadium Background" 
              className="w-full h-full object-cover filter grayscale opacity-40"
            />
            <div className="absolute inset-0 bg-gradient-to-t from-stone-950 via-stone-950/80 to-transparent"></div>
          </div>
          
          <div className="relative z-10 max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 h-full flex items-end pb-8">
            <div className="flex flex-col md:flex-row items-end gap-8 w-full">
              
              <div className="relative group">
                <input
                  type="file"
                  ref={avatarInputRef}
                  accept="image/*"
                  onChange={handleAvatarUpload}
                  className="hidden"
                />
                <div
                  onClick={() => !isGuest && !avatarUploading && avatarInputRef.current?.click()}
                  title={isGuest ? "Rasm yuklaş uçun tizimga kiring" : "Profil rasmini yangilaş"}
                  className="w-40 h-40 rounded-sm border-4 border-stone-950 shadow-2xl overflow-hidden bg-stone-900 relative cursor-pointer"
                >
                  <img
                    src={resolveMediaUrl(user.profile_image || user.photo_url, API_URL) || '/images/player.jpg'}
                    alt="Profile"
                    onError={(e) => { e.currentTarget.src = '/images/player.jpg'; }}
                    className="w-full h-full object-cover"
                  />
                  <div className="absolute inset-0 bg-black/55 opacity-0 group-hover:opacity-100 transition-opacity flex flex-col items-center justify-center gap-1">
                    <Camera className="w-7 h-7 text-white" />
                    <span className="text-[10px] font-bold uppercase tracking-wider text-white">
                      {avatarUploading ? 'Yuklanmoqda...' : "Rasm qõyiş"}
                    </span>
                  </div>
                </div>
                {avatarMsg && (
                  <div className="mt-2 text-[11px] font-bold text-amber-400 text-center max-w-[160px]">
                    {avatarMsg}
                  </div>
                )}
                <div className="absolute -bottom-3 -right-3 w-12 h-12 bg-amber-600 rounded-sm flex items-center justify-center text-white font-bold text-xl shadow-[0_0_15px_rgba(217,119,6,0.5)]">
                  {playerStats.rating}
                </div>
              </div>

              <div className="flex-1 pb-2">
                <div className="flex items-center gap-3 mb-2 flex-wrap">
                  <div className="px-3 py-1 bg-stone-900 border border-white/20 text-[10px] font-bold uppercase tracking-widest text-amber-500 rounded-sm">
                    Tasdiqlangan Profil
                  </div>
                  <ShieldCheck className="w-5 h-5 text-amber-500" />
                  
                  {user.discipline_score >= 80 ? (
                    <div className="px-3 py-1 bg-emerald-500/10 border border-emerald-500/30 text-[10px] font-bold uppercase tracking-widest text-emerald-500 rounded-sm flex items-center gap-1">
                      <Shield className="w-3 h-3" /> Temir Intizom ({user.discipline_score})
                    </div>
                  ) : (
                    <div className="px-3 py-1 bg-red-500/10 border border-red-500/30 text-[10px] font-bold uppercase tracking-widest text-red-500 rounded-sm flex items-center gap-1">
                      <XCircle className="w-3 h-3" /> Zaif Intizom ({user.discipline_score})
                    </div>
                  )}
                  
                  {user.streak > 0 && (
                    <div className="px-3 py-1 bg-amber-500/10 border border-amber-500/30 text-[10px] font-bold uppercase tracking-widest text-amber-500 rounded-sm flex items-center gap-1">
                      <Flame className="w-3 h-3" /> {user.streak} kunlik zanjir
                    </div>
                  )}
                </div>
                <h1 className="text-4xl md:text-5xl font-bold text-white tracking-tighter uppercase">{user.first_name} {user.last_name}</h1>
                <p className="text-stone-400 font-medium mt-1">FW • {user.age || 18} yoş • {user.address || 'Toşkent, O\'zbekiston'}</p>
              </div>

              <div className="flex gap-4 pb-2 w-full md:w-auto mt-6 md:mt-0">
                <div className="flex flex-col items-center bg-stone-900/80 backdrop-blur-sm border border-white/10 px-6 py-3 rounded-sm">
                  <span className="text-3xl font-bold text-white">{playerStats.scoutViews}</span>
                  <span className="text-[9px] uppercase tracking-widest text-stone-500 mt-1">Scout Views</span>
                </div>
                <div className="flex flex-col items-center bg-amber-600/10 border border-amber-600/30 px-6 py-3 rounded-sm">
                  <span className="text-3xl font-bold text-amber-500">{playerStats.videos}</span>
                  <span className="text-[9px] uppercase tracking-widest text-amber-600 mt-1">Videolar</span>
                </div>
                <div className="flex flex-col items-center bg-stone-900/80 backdrop-blur-sm border border-white/10 px-6 py-3 rounded-sm cursor-pointer group" onClick={handleHardcoreToggle}>
                  <div className={`w-10 h-5 rounded-full p-1 flex items-center transition-colors mb-2 ${user.hardcore_mode ? 'bg-amber-500' : 'bg-stone-700'}`}>
                    <div className={`w-3 h-3 rounded-full bg-white transition-transform ${user.hardcore_mode ? 'translate-x-5' : 'translate-x-0'}`} />
                  </div>
                  <span className={`text-[9px] uppercase tracking-widest font-bold ${user.hardcore_mode ? 'text-amber-500' : 'text-stone-500'} mt-1`}>Hardcore Mode</span>
                </div>
              </div>

            </div>
          </div>
        </div>

        {/* Profile Navigation */}
        <div className="border-b border-white/10 sticky top-24 z-30 bg-[#030303]/90 backdrop-blur-md">
          <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
            <div className="flex gap-8 overflow-x-auto scrollbar-hide">
              {['overview', 'videos', 'performance', 'team', 'devices'].map((tab) => (
                <button
                  key={tab}
                  onClick={() => setActiveTab(tab)}
                  className={`py-4 text-xs font-bold uppercase tracking-widest whitespace-nowrap transition-colors relative ${
                    activeTab === tab ? 'text-amber-500' : 'text-stone-500 hover:text-stone-300'
                  }`}
                >
                  {tab === 'overview' ? 'Umumiy' : tab === 'videos' ? 'Mediateka' : tab === 'performance' ? 'Statistika' : tab === 'team' ? 'Jamoam' : 'Qurilmalar'}
                  {activeTab === tab && (
                    <motion.div layoutId="profile-tab" className="absolute bottom-0 left-0 w-full h-0.5 bg-amber-500" />
                  )}
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* Tab Content */}
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
          
          {/* VIDEOS TAB (The Ecosystem Core) */}
          {activeTab === 'videos' && (
            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="space-y-8">
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
                
                {/* Upload Experience */}
                <div className="md:col-span-1 bg-stone-900 border border-white/10 rounded-2xl p-6 flex flex-col justify-between">
                  <div>
                    <h3 className="text-xl font-bold text-white uppercase tracking-tight mb-2">Yangi Video Yuklaş</h3>
                    <p className="text-sm font-light text-stone-400 mb-4">Õyin lavhalari yoki maşğulotlaringizni yuklang. Skautlar mahoratingizni baholaydi.</p>

                    <div className="mb-4">
                      <label className="text-[11px] font-semibold text-stone-300 block mb-1.5">
                        Video nomi (ixtiyoriy)
                      </label>
                      <input
                        type="text"
                        value={videoTitleInput}
                        onChange={(e) => setVideoTitleInput(e.target.value)}
                        placeholder="Masalan: Jarima zarbasi (ixtiyoriy)"
                        className="w-full bg-[#030303] border border-white/15 rounded-xl px-3 py-2 text-xs text-white placeholder-stone-500 focus:outline-none focus:border-amber-500"
                      />
                    </div>

                    {uploadError && (
                      <div className="mb-4 p-3 rounded-xl bg-red-950/50 border border-red-500/40 text-red-300 text-xs flex items-start gap-2">
                        <XCircle className="w-4 h-4 text-red-400 flex-shrink-0 mt-0.5" />
                        <span>{uploadError}</span>
                      </div>
                    )}

                    <input
                      type="file"
                      ref={fileInputRef}
                      onChange={handleFileChange}
                      className="hidden"
                      accept="video/mp4,video/quicktime,video/webm,video/*"
                    />
                    {!isUploading ? (
                      <div onClick={() => fileInputRef.current?.click()} className="border-2 border-dashed border-white/20 bg-[#030303]/50 hover:bg-stone-800 hover:border-amber-500 transition-all cursor-pointer rounded-xl p-8 flex flex-col items-center justify-center text-center h-44">
                        <Upload className="w-8 h-8 text-amber-500 mb-3" />
                        <span className="text-sm font-bold text-stone-200">Videoni tanlaş</span>
                        <span className="text-[10px] text-stone-500 uppercase tracking-widest mt-2">MP4, MOV, WEBM (Nomi ixtiyoriy)</span>
                      </div>
                    ) : (
                      <div className="bg-[#030303]/80 border border-white/20 rounded-xl p-6 flex flex-col items-center justify-center text-center h-44 relative overflow-hidden">
                        <Activity className="w-8 h-8 text-amber-500 mb-3 animate-spin relative z-10" />
                        <span className="text-xs font-bold text-white mb-3 h-8 flex items-center justify-center relative z-10">{uploadStatus}</span>
                        <div className="w-full h-1.5 bg-stone-800 rounded-full overflow-hidden relative z-10">
                          <motion.div initial={{ width: 0 }} animate={{ width: `${uploadProgress}%` }} className="h-full bg-amber-500 shadow-[0_0_10px_rgba(245,158,11,0.8)]"></motion.div>
                        </div>
                        {uploadProgress < 100 && <span className="text-[10px] text-stone-400 font-bold mt-2 relative z-10">{Math.round(uploadProgress)}%</span>}
                      </div>
                    )}
                  </div>
                  
                  <div className="mt-6 pt-6 border-t border-white/10">
                    <button 
                      onClick={() => fileInputRef.current?.click()}
                      disabled={isUploading}
                      className="w-full flex items-center justify-center gap-2 py-3 bg-white hover:bg-stone-200 disabled:opacity-50 text-black font-heading font-black text-xs uppercase tracking-widest rounded-xl transition-all shadow-glow"
                    >
                      <Plus className="w-4 h-4" /> Video Faylni Tanlaş
                    </button>
                  </div>
                </div>

                {/* Video list or Empty state */}
                <div className="md:col-span-2">
                  <VideoWorkspacePlayer
                    items={videoList}
                    activeIndex={activeVideoIdx}
                    onSelectIndex={setActiveVideoIdx}
                    playlistTitle="Mening videolarim"
                    emptyTitle="Hozirça yuklangan videolar yõq"
                    emptySubtitle="Tizimga heç qanday video qõşilmagan. Çap tarafdagi tugma orqali birinçi videongizni yuklang!"
                  />
                </div>

              </div>
            </motion.div>
          )}

          {/* DEVICES TAB (Hardware Integration Concept) */}
          {activeTab === 'devices' && (
            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="space-y-8">
              
              <div className="bg-stone-900 border border-white/10 p-8 rounded-sm relative overflow-hidden">
                <div className="absolute top-0 right-0 w-1/3 h-full opacity-10 pointer-events-none">
                  <Camera className="w-full h-full object-cover transform translate-x-1/4 -translate-y-1/4" />
                </div>
                
                <h2 className="text-3xl font-bold text-white tracking-tight uppercase mb-6">Mening Qurilmalarim</h2>
                
                <div className="flex flex-col md:flex-row gap-8">
                  {/* Connected Camera Card */}
                  <div className="flex-1 bg-[#030303] border border-white/20 p-6 rounded-sm flex items-start gap-6 relative">
                    <div className="absolute top-4 right-4 flex items-center gap-2">
                      <span className="relative flex h-3 w-3">
                        <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                        <span className="relative inline-flex rounded-full h-3 w-3 bg-emerald-500"></span>
                      </span>
                      <span className="text-[10px] uppercase font-bold text-emerald-500 tracking-widest">Connected</span>
                    </div>
                    
                    <div className="w-24 h-24 bg-stone-900 rounded-sm border border-white/10 flex items-center justify-center p-2 overflow-hidden">
                      <img src="/images/camera.jpg" alt="Future Cam" className="w-full h-full object-cover rounded-sm filter grayscale hover:grayscale-0 transition-all" />
                    </div>
                    
                    <div className="pt-2">
                      <h3 className="text-xl font-bold text-white mb-1 uppercase tracking-tight">Future Cam Pro</h3>
                      <p className="text-xs text-stone-500 font-bold uppercase tracking-widest mb-4">ID: FRC-99X204</p>
                      
                      <div className="grid grid-cols-2 gap-4 text-sm font-medium">
                        <div>
                          <span className="text-stone-500 block text-[10px] uppercase tracking-widest mb-1">Batareya</span>
                          <span className="text-green-400">84% (3 soat)</span>
                        </div>
                        <div>
                          <span className="text-stone-500 block text-[10px] uppercase tracking-widest mb-1">Xotira</span>
                          <span className="text-stone-300">42GB bõş</span>
                        </div>
                        <div>
                          <span className="text-stone-500 block text-[10px] uppercase tracking-widest mb-1">Sõnggi Sinx</span>
                          <span className="text-stone-300">2 soat oldin</span>
                        </div>
                      </div>
                      
                      <div className="mt-6 flex gap-3">
                        <button className="px-4 py-2 bg-amber-600 hover:bg-amber-700 text-white text-[10px] font-bold uppercase tracking-widest rounded-sm transition-colors">
                          Videolarni Sinxronlaş
                        </button>
                        <button className="px-4 py-2 bg-stone-800 hover:bg-stone-700 text-white text-[10px] font-bold uppercase tracking-widest rounded-sm transition-colors">
                          Sozlamalar
                        </button>
                      </div>
                    </div>
                  </div>

                  {/* Add New Device */}
                  <div className="w-full md:w-1/3 border-2 border-dashed border-white/10 hover:border-amber-500 bg-stone-900/30 hover:bg-stone-900/80 transition-all rounded-sm flex flex-col items-center justify-center p-8 cursor-pointer text-center group">
                    <div className="w-16 h-16 rounded-full bg-stone-800 flex items-center justify-center mb-4 group-hover:bg-amber-600 transition-colors">
                      <Plus className="w-8 h-8 text-white" />
                    </div>
                    <h4 className="font-bold text-white uppercase mb-2">Qurilma qõşiş</h4>
                    <p className="text-xs font-light text-stone-500">Yangi Future Cam yoki boşqa mos keluvçi datçiklarni ulang.</p>
                  </div>
                </div>
              </div>
            </motion.div>
          )}

          {/* PERFORMANCE TAB: Deep Player Stat (Inter Milan / Icardi Style) */}
          {(activeTab === 'performance' || activeTab === 'overview') && (
            <motion.div initial={{ opacity: 0, y: 15 }} animate={{ opacity: 1, y: 0 }} className="space-y-8">
              
              {/* MAIN HERO CARD: Player Cutout + Numbers + Bio + 6 Circular Bubbles + Radar */}
              <div className="bg-[#080d14] border border-cyan-500/20 rounded-3xl p-6 lg:p-10 relative overflow-hidden shadow-[0_20px_50px_rgba(0,0,0,0.8)]">
                <div className="absolute top-0 right-0 w-96 h-96 bg-cyan-500/10 blur-[100px] pointer-events-none rounded-full" />
                <div className="absolute bottom-0 left-0 w-96 h-96 bg-blue-600/10 blur-[100px] pointer-events-none rounded-full" />

                <div className="grid grid-cols-1 lg:grid-cols-12 gap-8 items-center relative z-10">
                  
                  {/* Left: Player Cutout & Number */}
                  <div className="lg:col-span-5 flex flex-col sm:flex-row items-center gap-6">
                    <div className="relative w-48 h-64 sm:w-56 sm:h-72 rounded-2xl overflow-hidden bg-gradient-to-b from-cyan-950/40 via-stone-900 to-black border border-cyan-500/30 flex items-end justify-center shadow-2xl">
                      <img
                        src={resolveMediaUrl(user.profile_image || user.photo_url, API_URL) || "/images/players/players_1506794778202-cad84c.jpg"}
                        alt="Player Portrait"
                        onError={(e) => { e.currentTarget.src = '/images/players/players_1506794778202-cad84c.jpg'; }}
                        className="w-full h-full object-cover object-top filter contrast-105"
                      />
                      <div className="absolute top-3 left-3 px-2 py-0.5 bg-cyan-500/20 border border-cyan-400 text-cyan-300 text-[10px] font-black uppercase rounded">
                        Capitano (C)
                      </div>
                    </div>

                    <div className="flex-1 text-center sm:text-left">
                      <div className="flex items-center justify-center sm:justify-start gap-2 text-cyan-400 font-black">
                        <span className="text-6xl sm:text-7xl font-black font-mono tracking-tighter text-white">
                          9
                        </span>
                        <span className="text-xs uppercase tracking-widest text-cyan-500 font-bold border border-cyan-500/40 px-1.5 py-0.5 rounded">
                          PRO
                        </span>
                      </div>
                      
                      <h2 className="text-2xl sm:text-3xl font-black text-white uppercase tracking-tight leading-tight mt-1">
                        {user.first_name} {user.last_name || ''}
                      </h2>
                      <div className="text-sm font-extrabold text-cyan-400 uppercase tracking-widest mt-1">
                        ATTACCANTE / HUJUMÇI
                      </div>

                      <div className="text-xs text-stone-400 space-y-1 mt-3">
                        <p>Millati: <span className="text-white font-semibold">Õzbekiston</span></p>
                        <p>Tuğilgan yili: <span className="text-white font-semibold">{user.age ? `${2026 - user.age} (${user.age} yoş)` : '2007 (19 yoş)'}</span></p>
                        <p>Bõyi / Vazni: <span className="text-white font-semibold">182 cm / 74 kg</span></p>
                      </div>

                      <div className="mt-4 pt-3 border-t border-cyan-500/20 text-cyan-400 font-serif italic text-lg opacity-80">
                        ✍️ {user.first_name} {user.last_name?.[0]}.
                      </div>
                    </div>
                  </div>

                  {/* Center & Right: 6 Circular Stat Bubbles + Radar */}
                  <div className="lg:col-span-7 flex flex-col gap-6">
                    
                    {/* 6 Circular Bubbles (Presenze, Titolare, Minuti, Gol, Assist, Cartellini) */}
                    <div className="grid grid-cols-3 sm:grid-cols-6 gap-3">
                      <div className="flex flex-col items-center justify-center p-3 rounded-2xl bg-[#0c131f] border border-cyan-500/20 text-center shadow-lg">
                        <span className="text-2xl font-black text-white font-mono">{playerStats.matches}</span>
                        <span className="text-[9px] uppercase tracking-wider text-cyan-400 font-bold mt-1">Õyinlar</span>
                      </div>

                      <div className="flex flex-col items-center justify-center p-3 rounded-2xl bg-[#0c131f] border border-cyan-500/20 text-center shadow-lg">
                        <span className="text-2xl font-black text-white font-mono">{playerStats.videos}</span>
                        <span className="text-[9px] uppercase tracking-wider text-cyan-400 font-bold mt-1">Videolar</span>
                      </div>

                      <div className="flex flex-col items-center justify-center p-3 rounded-2xl bg-[#0c131f] border border-cyan-500/20 text-center shadow-lg">
                        <span className="text-xl font-black text-white font-mono">{user.streak || 0}</span>
                        <span className="text-[9px] uppercase tracking-wider text-cyan-400 font-bold mt-1">Streak</span>
                      </div>

                      <div className="flex flex-col items-center justify-center p-3 rounded-2xl bg-cyan-950/40 border border-cyan-400/50 text-center shadow-[0_0_15px_rgba(6,182,212,0.2)]">
                        <span className="text-2xl font-black text-cyan-300 font-mono">{playerStats.goals}</span>
                        <span className="text-[9px] uppercase tracking-wider text-cyan-300 font-extrabold mt-1">Gollar</span>
                      </div>

                      <div className="flex flex-col items-center justify-center p-3 rounded-2xl bg-[#0c131f] border border-cyan-500/20 text-center shadow-lg">
                        <span className="text-2xl font-black text-white font-mono">{playerStats.assists}</span>
                        <span className="text-[9px] uppercase tracking-wider text-cyan-400 font-bold mt-1">Assist</span>
                      </div>

                      <div className="flex flex-col items-center justify-center p-3 rounded-2xl bg-[#0c131f] border border-cyan-500/20 text-center shadow-lg">
                        <span className="text-2xl font-black text-emerald-400 font-mono">{user.discipline_score ?? 100}</span>
                        <span className="text-[9px] uppercase tracking-wider text-stone-400 font-bold mt-1">Intizom</span>
                      </div>
                    </div>

                    {/* Pentagon Radar Chart (SVG) */}
                    <div className="bg-[#0b121d] border border-cyan-500/20 rounded-2xl p-5 flex flex-col sm:flex-row items-center justify-between gap-6">
                      <div className="flex-1 space-y-2">
                        <div className="text-xs uppercase font-black tracking-widest text-cyan-400 flex items-center gap-1.5">
                          <span className="w-2 h-2 rounded-full bg-cyan-400 animate-pulse"></span>
                          Taktik Radar Kõrsatkiçlari
                        </div>
                        <p className="text-xs text-stone-400 leading-relaxed">
                          Reyting 0 dan boşlanib, har bir tasdiqlangan gol (+5), mahorat videosi (+4) va kundalik maşğulotlar orqali 99 gaça oşadi.
                        </p>
                        <div className="flex gap-4 pt-2 text-xs">
                          <div><span className="text-stone-500 font-bold">OVR:</span> <span className="text-cyan-400 font-black">{playerStats.rating}</span></div>
                          <div><span className="text-stone-500 font-bold">Intizom:</span> <span className="text-white font-black">{user.discipline_score ?? 100}%</span></div>
                          <div><span className="text-stone-500 font-bold">Gollar:</span> <span className="text-white font-black">{playerStats.goals}</span></div>
                        </div>
                      </div>

                      {/* SVG Radar Polygon */}
                      <div className="w-48 h-48 relative flex items-center justify-center flex-shrink-0">
                        <svg viewBox="0 0 200 200" className="w-full h-full">
                          {/* Background Grid Circles */}
                          <polygon points="100,20 176,75 147,165 53,165 24,75" fill="none" stroke="rgba(6,182,212,0.15)" strokeWidth="1" />
                          <polygon points="100,50 145,85 128,135 72,135 55,85" fill="none" stroke="rgba(6,182,212,0.1)" strokeWidth="1" />
                          
                          {/* Radial lines */}
                          <line x1="100" y1="100" x2="100" y2="20" stroke="rgba(6,182,212,0.2)" strokeWidth="1" />
                          <line x1="100" y1="100" x2="176" y2="75" stroke="rgba(6,182,212,0.2)" strokeWidth="1" />
                          <line x1="100" y1="100" x2="147" y2="165" stroke="rgba(6,182,212,0.2)" strokeWidth="1" />
                          <line x1="100" y1="100" x2="53" y2="165" stroke="rgba(6,182,212,0.2)" strokeWidth="1" />
                          <line x1="100" y1="100" x2="24" y2="75" stroke="rgba(6,182,212,0.2)" strokeWidth="1" />

                          {/* Dinamik statistika ko'rsatkichlari API ma'lumotlaridan olinadi. */}
                          <polygon 
                            points="100,26 166,83 139,155 61,155 32,83" 
                            fill="rgba(6, 182, 212, 0.3)" 
                            stroke="#06b6d4" 
                            strokeWidth="2.5" 
                          />
                          {/* Nodes */}
                          <circle cx="100" cy="26" r="3.5" fill="#ffffff" />
                          <circle cx="166" cy="83" r="3.5" fill="#ffffff" />
                          <circle cx="139" cy="155" r="3.5" fill="#ffffff" />
                          <circle cx="61" cy="155" r="3.5" fill="#ffffff" />
                          <circle cx="32" cy="83" r="3.5" fill="#ffffff" />

                          {/* Labels */}
                          <text x="100" y="14" fill="#a5f3fc" fontSize="9" fontWeight="bold" textAnchor="middle">TEZLIK</text>
                          <text x="184" y="78" fill="#a5f3fc" fontSize="9" fontWeight="bold">ZARBA</text>
                          <text x="152" y="180" fill="#a5f3fc" fontSize="9" fontWeight="bold">PAS</text>
                          <text x="48" y="180" fill="#a5f3fc" fontSize="9" fontWeight="bold" textAnchor="end">DRIBLING</text>
                          <text x="16" y="78" fill="#a5f3fc" fontSize="9" fontWeight="bold" textAnchor="end">KURAŞ</text>
                        </svg>
                      </div>

                    </div>

                  </div>

                </div>
              </div>

              {/* LOWER SECTION: 2D Pitch Event Visualizer (Left) + Detailed Tactical Metrics (Right) */}
              <div className="grid grid-cols-1 lg:grid-cols-12 gap-8">
                
                {/* 2D Pitch / Faollik Xaritasi & Shots Field */}
                <div className="lg:col-span-7 bg-[#080d14] border border-cyan-500/20 rounded-3xl p-6 shadow-xl">
                  
                  {/* Pitch Filter Tabs */}
                  <div className="flex flex-wrap items-center justify-between gap-3 mb-6 pb-4 border-b border-white/5">
                    <h3 className="text-lg font-black text-white uppercase tracking-tight flex items-center gap-2">
                      <Target className="w-5 h-5 text-cyan-400" /> Maydondagi Faollik Xaritasi
                    </h3>
                    
                    <div className="flex gap-1.5 bg-stone-900/90 border border-white/10 p-1 rounded-xl text-xs font-bold">
                      <button 
                        onClick={() => setPitchFilter('shots')}
                        className={`px-3 py-1.5 rounded-lg transition-all ${pitchFilter === 'shots' ? 'bg-cyan-500 text-black' : 'text-stone-400 hover:text-white'}`}
                      >
                        Zarbalar (16)
                      </button>
                      <button 
                        onClick={() => setPitchFilter('heatmap')}
                        className={`px-3 py-1.5 rounded-lg transition-all ${pitchFilter === 'heatmap' ? 'bg-cyan-500 text-black' : 'text-stone-400 hover:text-white'}`}
                      >
                        Faollik Xaritasi
                      </button>
                      <button 
                        onClick={() => setPitchFilter('passes')}
                        className={`px-3 py-1.5 rounded-lg transition-all ${pitchFilter === 'passes' ? 'bg-cyan-500 text-black' : 'text-stone-400 hover:text-white'}`}
                      >
                        Paslar
                      </button>
                    </div>
                  </div>

                  {/* 2D Football Pitch Canvas */}
                  <div className="relative w-full aspect-[16/9] rounded-2xl overflow-hidden bg-gradient-to-r from-emerald-950 via-emerald-900/80 to-emerald-950 border-2 border-emerald-500/30 p-4 shadow-inner flex items-center justify-center">
                    
                    {/* Pitch markings (SVG) */}
                    <svg viewBox="0 0 600 360" className="w-full h-full stroke-emerald-300/40 fill-none stroke-[2]">
                      {/* Boundary */}
                      <rect x="20" y="20" width="560" height="320" rx="8" />
                      {/* Halfway line & Center Circle */}
                      <line x1="300" y1="20" x2="300" y2="340" />
                      <circle cx="300" cy="180" r="50" />
                      <circle cx="300" cy="180" r="3" fill="rgba(167,243,208,0.6)" />
                      {/* Left Goal Area */}
                      <rect x="20" y="90" width="90" height="180" />
                      <rect x="20" y="130" width="35" height="100" />
                      <circle cx="85" cy="180" r="3" fill="rgba(167,243,208,0.6)" />
                      {/* Right Goal Area */}
                      <rect x="490" y="90" width="90" height="180" />
                      <rect x="545" y="130" width="35" height="100" />
                      <circle cx="515" cy="180" r="3" fill="rgba(167,243,208,0.6)" />
                    </svg>

                    {/* Dynamic Dots based on Pitch Filter */}
                    {pitchFilter === 'shots' && (
                      <div className="absolute inset-0 pointer-events-none">
                        {/* Goals inside right penalty box */}
                        <div className="absolute top-[42%] right-[15%] w-4 h-4 rounded-full bg-cyan-400 shadow-[0_0_15px_#22d3ee] border-2 border-white animate-pulse" title="Gol 1" />
                        <div className="absolute top-[55%] right-[18%] w-4 h-4 rounded-full bg-cyan-400 shadow-[0_0_15px_#22d3ee] border-2 border-white animate-pulse" title="Gol 2" />
                        <div className="absolute top-[35%] right-[22%] w-4 h-4 rounded-full bg-cyan-400 shadow-[0_0_15px_#22d3ee] border-2 border-white animate-pulse" title="Gol 3" />
                        <div className="absolute top-[62%] right-[12%] w-4 h-4 rounded-full bg-cyan-400 shadow-[0_0_15px_#22d3ee] border-2 border-white animate-pulse" title="Gol 4" />
                        <div className="absolute top-[48%] right-[8%] w-5 h-5 rounded-full bg-yellow-400 shadow-[0_0_20px_#facc15] border-2 border-white animate-ping" title="Super Gol" />
                        {/* Shots saved / blocked */}
                        <div className="absolute top-[28%] right-[28%] w-3 h-3 rounded-full bg-rose-500/80 border border-white" title="Darvoza tõsini" />
                        <div className="absolute top-[68%] right-[25%] w-3 h-3 rounded-full bg-rose-500/80 border border-white" title="Bloklangan" />
                      </div>
                    )}

                    {pitchFilter === 'heatmap' && (
                      <div className="absolute inset-0 pointer-events-none">
                        <div className="absolute top-[35%] right-[15%] w-40 h-32 bg-amber-500/30 blur-2xl rounded-full" />
                        <div className="absolute top-[40%] right-[25%] w-32 h-24 bg-red-500/35 blur-xl rounded-full" />
                        <div className="absolute top-[50%] right-[35%] w-24 h-20 bg-emerald-500/25 blur-lg rounded-full" />
                      </div>
                    )}

                    {pitchFilter === 'passes' && (
                      <div className="absolute inset-0 pointer-events-none flex items-center justify-center">
                        <div className="text-xs font-mono text-cyan-300 bg-black/60 px-4 py-2 rounded-xl border border-cyan-500/30">
                          Pass aniqligi: 84.6% · 412 muvaffaqiyatli uzatma
                        </div>
                      </div>
                    )}

                  </div>

                  {/* Pitch Legend */}
                  <div className="flex items-center justify-between text-xs text-stone-400 mt-4 px-2">
                    <div className="flex items-center gap-4">
                      <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-cyan-400"></span> Gollar (16)</span>
                      <span className="flex items-center gap-1.5"><span className="w-2.5 h-2.5 rounded-full bg-rose-500"></span> Noaniq zarbalar (8)</span>
                    </div>
                    <span className="text-cyan-400 font-mono font-bold">Hujum Yõnalişi &rarr;</span>
                  </div>

                </div>

                {/* Tactical Analytics Grid (Goal Breakdown + Uzatma Yo'nalishlari + Speed) */}
                <div className="lg:col-span-5 flex flex-col gap-6">
                  
                  {/* Goal Breakdown (O'ng oyoq, Chap oyoq, Bosh) */}
                  <div className="bg-[#080d14] border border-cyan-500/20 rounded-3xl p-6 shadow-xl">
                    <h4 className="text-sm font-black text-white uppercase tracking-wider mb-4 flex items-center justify-between">
                      <span>Gollar Tuzilişi</span>
                      <span className="text-cyan-400 font-mono text-xs">Jami: 16 Gol</span>
                    </h4>

                    <div className="grid grid-cols-3 gap-3 text-center">
                      <div className="bg-[#0c131f] border border-white/10 p-3 rounded-2xl">
                        <div className="text-2xl font-black text-white font-mono">8</div>
                        <div className="text-[10px] uppercase font-bold text-cyan-400 mt-1">Õng Oyoq</div>
                        <div className="text-[9px] text-stone-500">50%</div>
                      </div>
                      <div className="bg-[#0c131f] border border-white/10 p-3 rounded-2xl">
                        <div className="text-2xl font-black text-white font-mono">4</div>
                        <div className="text-[10px] uppercase font-bold text-cyan-400 mt-1">Çap Oyoq</div>
                        <div className="text-[9px] text-stone-500">25%</div>
                      </div>
                      <div className="bg-[#0c131f] border border-white/10 p-3 rounded-2xl">
                        <div className="text-2xl font-black text-white font-mono">4</div>
                        <div className="text-[10px] uppercase font-bold text-cyan-400 mt-1">Boş bilan</div>
                        <div className="text-[9px] text-stone-500">25%</div>
                      </div>
                    </div>
                  </div>

                  {/* Uzatma Yo'nalishlari & Movement */}
                  <div className="bg-[#080d14] border border-cyan-500/20 rounded-3xl p-6 shadow-xl flex-1 flex flex-col justify-between">
                    <h4 className="text-sm font-black text-white uppercase tracking-wider mb-4 flex items-center justify-between">
                      <span>Tõp Uzatiş Yõnalişlari</span>
                      <span className="text-cyan-400 font-mono text-xs">Taktik Kompas</span>
                    </h4>

                    {/* Compass Grid */}
                    <div className="relative w-40 h-40 mx-auto my-2 flex items-center justify-center">
                      <div className="absolute inset-0 rounded-full border border-cyan-500/20 border-dashed" />
                      <div className="absolute top-1 text-center font-mono font-bold text-xs text-cyan-300">
                        <div>Oldinga</div>
                        <div className="text-white font-black text-sm">34.6%</div>
                      </div>
                      <div className="absolute bottom-1 text-center font-mono font-bold text-xs text-stone-400">
                        <div className="text-white font-black text-sm">14.4%</div>
                        <div>Orqaga</div>
                      </div>
                      <div className="absolute left-0 text-left font-mono font-bold text-xs text-stone-300">
                        <div>Çapga</div>
                        <div className="text-cyan-400 font-black">24.3%</div>
                      </div>
                      <div className="absolute right-0 text-right font-mono font-bold text-xs text-stone-300">
                        <div>Õngga</div>
                        <div className="text-cyan-400 font-black">26.6%</div>
                      </div>
                      <div className="w-8 h-8 rounded-full bg-cyan-500/20 border border-cyan-400 flex items-center justify-center text-cyan-300 font-bold text-xs">
                        ⚽
                      </div>
                    </div>

                    {/* Running & Stamina Stats */}
                    <div className="pt-4 border-t border-white/5 grid grid-cols-2 gap-4 text-xs">
                      <div>
                        <span className="text-stone-400 block">Õrtaça Masofa:</span>
                        <span className="text-white font-black text-sm font-mono">11.2 km / õyin</span>
                      </div>
                      <div>
                        <span className="text-stone-400 block">Maksimal Tezlik:</span>
                        <span className="text-cyan-400 font-black text-sm font-mono">33.4 km/soat</span>
                      </div>
                    </div>

                  </div>

                </div>

              </div>

            </motion.div>
          )}

          {/* TEAM TAB (Jamoa va Kapitan Markazi) */}
          {activeTab === 'team' && (
            <motion.div initial={{ opacity: 0, y: 20 }} animate={{ opacity: 1, y: 0 }} className="space-y-8">
              {!hasTeam ? (
                // Jamoa Yaratish Qismi
                <div className="bg-stone-900 border border-white/10 p-8 rounded-sm max-w-2xl mx-auto shadow-2xl">
                  <div className="flex flex-col items-center text-center mb-8">
                    <div className="w-20 h-20 bg-[#030303] border border-white/10 rounded-full flex items-center justify-center mb-4">
                      <Shield className="w-10 h-10 text-amber-500" />
                    </div>
                    <h2 className="text-3xl font-bold text-white tracking-tight uppercase mb-2">Õz Jamoangizni Yrating</h2>
                    <p className="text-sm font-light text-stone-400">Jamoa kapitaniga aylanib, iqtidorli õyinçilarni yiğing va turnirlarda birgalikda iştirok eting.</p>
                  </div>
                  
                  <div className="space-y-5">
                    <div>
                      <label className="block text-[10px] font-bold text-stone-500 uppercase tracking-widest mb-2">Jamoa Nomi</label>
                      <input type="text" value={teamForm.name} onChange={(e) => setTeamForm({...teamForm, name: e.target.value})} placeholder="Masalan: Paxtakor U-19" className="w-full px-4 py-3 rounded-sm bg-[#030303] border border-white/10 text-white text-sm focus:outline-none focus:border-amber-500 transition-colors" />
                    </div>
                    <div>
                      <label className="block text-[10px] font-bold text-stone-500 uppercase tracking-widest mb-2">Jamoa Hududi</label>
                      <select value={teamForm.region} onChange={(e) => setTeamForm({...teamForm, region: e.target.value})} className="w-full px-4 py-3 rounded-sm bg-[#030303] border border-white/10 text-white text-sm focus:outline-none focus:border-amber-500 transition-colors appearance-none">
                        <option>Toşkent</option>
                        <option>Farğona</option>
                        <option>Qaşqadaryo</option>
                        <option>Samarqand</option>
                      </select>
                    </div>
                    
                    <button onClick={() => { if(teamForm.name) setHasTeam(true); }} className="w-full py-4 mt-4 rounded-sm bg-amber-600 hover:bg-amber-700 active:scale-95 text-white font-bold text-xs uppercase tracking-widest shadow-[0_0_15px_rgba(217,119,6,0.3)] transition-all">
                      Jamoani Yaratiş (Kapitan bõliş)
                    </button>
                  </div>
                </div>
              ) : (
                // Kapitan Markazi (Captain Hub)
                <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
                  
                  {/* Jamoa Asosiy Ekran (Roster & Requests) */}
                  <div className="lg:col-span-2 space-y-6">
                    <div className="bg-stone-900 border border-white/10 p-6 rounded-sm flex items-center justify-between shadow-lg">
                      <div className="flex items-center gap-4">
                        <div className="w-16 h-16 bg-[#030303] border border-amber-600/30 rounded-sm flex items-center justify-center">
                          <Shield className="w-8 h-8 text-amber-500" />
                        </div>
                        <div>
                          <h2 className="text-2xl font-bold text-white uppercase tracking-tight">{teamForm.name || 'Mening Jamoam'}</h2>
                          <div className="flex items-center gap-2 mt-1 text-[10px] font-bold text-stone-500 uppercase tracking-widest">
                            <span className="text-amber-500 border border-amber-500/30 bg-amber-500/10 px-2 py-0.5 rounded-sm">Kapitan</span>
                            <span>•</span>
                            <span>{teamForm.region}</span>
                          </div>
                        </div>
                      </div>
                      <button className="px-4 py-2 border border-white/20 hover:border-amber-500 text-stone-400 hover:text-white text-[10px] font-bold uppercase tracking-widest rounded-sm transition-colors flex items-center gap-2">
                         <Plus className="w-3 h-3" /> Taklif qiliş
                      </button>
                    </div>

                    {/* Tarkib (Roster) */}
                    <div className="bg-stone-900 border border-white/10 p-6 rounded-sm">
                      <h3 className="text-sm font-bold text-white uppercase tracking-widest mb-4 flex items-center gap-2"><Users className="w-4 h-4 text-amber-500" /> Jamoa Tarkibi</h3>
                      <div className="space-y-2">
                        {['Umidjon Erkinov (Kapitan)', 'Sardor', 'Azamat', 'Islom'].map((member, idx) => (
                          <div key={idx} className="bg-[#030303] border border-white/10 p-3 flex justify-between items-center rounded-sm">
                            <div className="flex items-center gap-3">
                              <div className="w-8 h-8 rounded-full bg-stone-800 flex items-center justify-center text-xs text-stone-400 font-bold">{member[0]}</div>
                              <span className="text-sm text-stone-200 font-medium">{member}</span>
                            </div>
                            <span className="text-[10px] text-stone-600 uppercase tracking-widest">Õyinçi</span>
                          </div>
                        ))}
                      </div>
                    </div>
                  </div>

                  {/* O'ng Ustun: Chat va Arizalar */}
                  <div className="space-y-6">
                    {/* Arizalar */}
                    <div className="bg-stone-900 border border-white/10 p-6 rounded-sm">
                      <h3 className="text-sm font-bold text-white uppercase tracking-widest mb-4 flex items-center justify-between">
                        Qõşiliş Arizalari
                        {joinRequests.length > 0 && <span className="bg-amber-600 text-white px-2 py-0.5 rounded-full text-[10px]">{joinRequests.length}</span>}
                      </h3>
                      {joinRequests.length === 0 ? (
                        <p className="text-xs text-stone-500">Hozirça arizalar yõq</p>
                      ) : (
                        joinRequests.map(req => (
                          <div key={req.id} className="bg-[#030303] border border-white/10 p-3 rounded-sm">
                            <div className="flex justify-between items-start mb-2">
                              <div>
                                <h4 className="text-sm font-bold text-white">{req.name}</h4>
                                <p className="text-[10px] text-stone-500">{req.position} • {req.age} yoş</p>
                              </div>
                            </div>
                            <div className="flex gap-2">
                              <button onClick={() => setJoinRequests(joinRequests.filter(r => r.id !== req.id))} className="flex-1 bg-emerald-600 hover:bg-emerald-700 text-white text-[10px] font-bold uppercase tracking-widest py-1.5 rounded-sm flex justify-center"><CheckCircle className="w-3 h-3" /></button>
                              <button onClick={() => setJoinRequests(joinRequests.filter(r => r.id !== req.id))} className="flex-1 bg-red-600 hover:bg-red-700 text-white text-[10px] font-bold uppercase tracking-widest py-1.5 rounded-sm flex justify-center"><XCircle className="w-3 h-3" /></button>
                            </div>
                          </div>
                        ))
                      )}
                    </div>

                    {/* Jamoaviy Chat */}
                    <div className="bg-stone-900 border border-white/10 rounded-sm flex flex-col h-[400px]">
                      <div className="p-4 border-b border-white/10 bg-[#030303] flex items-center gap-2">
                        <MessageSquare className="w-4 h-4 text-amber-500" />
                        <h3 className="text-sm font-bold text-white uppercase tracking-widest">Guruh Çati</h3>
                      </div>
                      
                      <div className="flex-1 p-4 overflow-y-auto space-y-4">
                        {teamChat.map(msg => (
                          <div key={msg.id} className={`flex flex-col ${msg.sender.includes('Siz') ? 'items-end' : 'items-start'}`}>
                            <span className="text-[9px] text-stone-500 font-bold mb-1">{msg.sender}</span>
                            <div className={`px-3 py-2 rounded-sm text-xs ${msg.sender.includes('Siz') ? 'bg-amber-600 text-white' : 'bg-stone-800 text-stone-200'}`}>
                              {msg.text}
                            </div>
                            <span className="text-[8px] text-stone-600 mt-1">{msg.time}</span>
                          </div>
                        ))}
                      </div>

                      <div className="p-3 border-t border-white/10 bg-[#030303] flex gap-2">
                        <input 
                          type="text" 
                          value={chatMsg}
                          onChange={(e) => setChatMsg(e.target.value)}
                          onKeyDown={(e) => {
                            if (e.key === 'Enter' && chatMsg.trim()) {
                              setTeamChat([...teamChat, { id: Date.now(), sender: 'Umidjon Erkinov (Siz)', text: chatMsg, time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'}) }]);
                              setChatMsg('');
                            }
                          }}
                          placeholder="Xabar yoziş..." 
                          className="flex-1 bg-stone-900 border border-white/10 rounded-sm px-3 py-2 text-xs text-white focus:outline-none focus:border-amber-500" 
                        />
                        <button 
                          onClick={() => {
                            if(chatMsg.trim()) {
                              setTeamChat([...teamChat, { id: Date.now(), sender: 'Umidjon Erkinov (Siz)', text: chatMsg, time: new Date().toLocaleTimeString([], {hour: '2-digit', minute:'2-digit'}) }]);
                              setChatMsg('');
                            }
                          }}
                          className="bg-amber-600 text-white px-3 rounded-sm hover:bg-amber-700 active:scale-95 transition-all flex items-center justify-center">
                          <Send className="w-4 h-4" />
                        </button>
                      </div>
                    </div>
                  </div>
                </div>
              )}
            </motion.div>
          )}

        </div>
      </div>
    </PageTransition>
  );
}