import React, { useState, useRef, useEffect } from 'react';
import { Heart, MessageCircle, Share2, Play, ChevronLeft, Shield, Volume2, VolumeX, Video } from 'lucide-react';
import { Link } from 'react-router-dom';
import { API_URL } from '../config';
import { resolveMediaUrl, resolveVideoUrl } from '../utils/videoUtils';

const FALLBACK_REELS = [
  { id: 'demo_1', videoUrl: 'https://assets.mixkit.co/videos/preview/mixkit-player-kicking-a-football-in-a-stadium-42999-large.mp4', player: 'Umidjon Erkinov', avatar: '/images/players/players_1614632537190-23e414.jpg', club: 'Buxoro U-16', likes: '12.4K', comments: 342, description: "Ajoyib jarima zarbasi! 🚀🔥 #football #freekick #talents", ovr: 0, rating: 0, ratingType: 'bronze' },
  { id: 'demo_2', videoUrl: 'https://assets.mixkit.co/videos/preview/mixkit-legs-of-a-soccer-player-controlling-the-ball-43003-large.mp4', player: 'Azizbek Karimov', avatar: '/images/players/players_1506794778202-cad84c.jpg', club: 'Pakhtakor U-19', likes: '8.1K', comments: 120, description: "Maşğulotdagi tezlik va aniqlik. Hujumçi pozitsiyasiga moslaşuv ⚽️💪", ovr: 0, rating: 0, ratingType: 'bronze' },
  { id: 'demo_3', videoUrl: 'https://assets.mixkit.co/videos/preview/mixkit-soccer-player-running-on-the-grass-43004-large.mp4', player: 'Jasur Hasanov', avatar: '/images/players/players_1534438327276-14e530.jpg', club: 'Dinamo', likes: '4.5K', comments: 85, description: "Haqiqiy jangçi maydonda! Tõpni olib qõyiş bõyiça mahorat darsi 🛡️", ovr: 0, rating: 0, ratingType: 'bronze' }
];

const ReelItem = ({ reel, isActive, isMuted, onToggleMute }) => {
  const videoRef = useRef(null);
  const [isPlaying, setIsPlaying] = useState(false);
  const [isLiked, setIsLiked] = useState(false);
  const [videoError, setVideoError] = useState(false);

  const playableUrl = resolveVideoUrl(reel.videoUrl, API_URL);

  useEffect(() => {
    setVideoError(false);
    const vid = videoRef.current;
    if (!vid || !playableUrl) return;

    if (isActive) {
      vid.currentTime = 0;
      const playPromise = vid.play();
      if (playPromise && typeof playPromise.then === 'function') {
        playPromise.then(() => setIsPlaying(true)).catch(() => setIsPlaying(false));
      }
    } else {
      vid.pause();
      setIsPlaying(false);
    }
  }, [isActive, playableUrl]);

  const togglePlay = () => {
    const vid = videoRef.current;
    if (!vid || videoError) return;
    if (isPlaying) {
      vid.pause();
      setIsPlaying(false);
    } else {
      const p = vid.play();
      if (p && typeof p.then === 'function') {
        p.then(() => setIsPlaying(true)).catch(() => setIsPlaying(false));
      } else {
        setIsPlaying(true);
      }
    }
  };

  return (
    <div className="relative w-full h-[100dvh] snap-start bg-black flex justify-center items-center overflow-hidden">
      {/* Background Blur Poster */}
      <img
        src={reel.avatar || '/images/player.jpg'}
        alt={reel.player}
        onError={(e) => { e.currentTarget.src = '/images/player.jpg'; }}
        className="absolute inset-0 w-full h-full object-cover blur-sm opacity-40 pointer-events-none"
      />

      {!videoError && playableUrl ? (
        <video
          ref={videoRef}
          src={playableUrl}
          poster={reel.avatar || '/images/player.jpg'}
          className="absolute inset-0 w-full h-full object-cover z-10 cursor-pointer"
          loop
          playsInline
          muted={isMuted}
          onClick={togglePlay}
          onError={() => {
            setVideoError(true);
            setIsPlaying(false);
          }}
        />
      ) : (
        <div className="relative z-10 flex flex-col items-center justify-center p-6 text-center bg-black/70 rounded-2xl border border-white/10 max-w-xs mx-4">
          <Video className="w-10 h-10 text-amber-500 mb-2" />
          <p className="text-xs font-semibold text-stone-300">
            Video yuklanmadi yoki serverda topilmadi.
          </p>
        </div>
      )}

      {/* Dark Overlay for Text Readability */}
      <div className="absolute inset-0 z-10 bg-gradient-to-t from-black/80 via-black/15 to-black/30 pointer-events-none" />

      {/* Play Icon Overlay (z-20 so it is visible above video!) */}
      {!isPlaying && !videoError && (
        <div className="absolute inset-0 z-20 flex items-center justify-center pointer-events-none">
          <div className="w-16 h-16 bg-black/50 backdrop-blur-md rounded-full flex items-center justify-center text-white border border-white/20 shadow-lg">
            <Play className="w-8 h-8 ml-1" fill="currentColor" />
          </div>
        </div>
      )}

      {/* Top Header */}
      <div className="absolute top-0 left-0 w-full p-4 flex justify-between items-center z-20 pt-10 pb-4 bg-gradient-to-b from-black/80 to-transparent">
        <Link to="/" className="w-10 h-10 bg-black/40 backdrop-blur-md rounded-full flex items-center justify-center text-white">
          <ChevronLeft className="w-6 h-6" />
        </Link>
        <div className="px-4 py-1.5 bg-black/40 backdrop-blur-md border border-white/10 rounded-full text-[10px] font-black uppercase tracking-widest text-white shadow-lg">
          Iqtidorlar Videosi
        </div>
        <button
          type="button"
          onClick={onToggleMute}
          aria-label={isMuted ? 'Ovozni yoqiş' : "Ovozni õçiriş"}
          className="w-10 h-10 bg-black/40 backdrop-blur-md rounded-full flex items-center justify-center text-white border border-white/10"
        >
          {isMuted ? <VolumeX className="w-5 h-5" /> : <Volume2 className="w-5 h-5" />}
        </button>
      </div>

      {/* Bottom Content Area */}
      <div className="absolute bottom-0 left-0 w-full p-4 pb-20 z-20 pointer-events-none">
        <div className="flex items-center gap-3 mb-3 pointer-events-auto">
          <div className="relative">
            <img
              src={resolveMediaUrl(reel.avatar, API_URL) || '/images/player.jpg'}
              alt="Avatar"
              onError={(e) => { e.currentTarget.src = '/images/player.jpg'; }}
              className="w-12 h-12 rounded-full border-2 border-amber-500 object-cover shadow-lg"
            />
            <div className={`absolute -bottom-2 -right-2 w-6 h-6 rounded-full flex items-center justify-center text-[8px] font-black border border-black shadow-md ${
              reel.ratingType === 'gold'
                ? 'bg-amber-400 text-stone-950'
                : reel.ratingType === 'silver'
                ? 'bg-stone-300 text-stone-900'
                : 'bg-amber-700 text-white'
            }`}>
              {reel.ovr ?? 0}
            </div>
          </div>
          <div>
            <h3 className="text-white font-black text-lg uppercase tracking-tight flex items-center gap-1">
              {reel.player} <Shield className="w-4 h-4 text-blue-400" fill="currentColor" />
            </h3>
            <span className="text-amber-500 text-[10px] font-bold uppercase tracking-widest">{reel.club}</span>
          </div>
        </div>

        <p className="text-white/90 text-sm w-3/4 mb-4 drop-shadow-md">
          {reel.description}
        </p>

        <div className="flex items-center gap-2 px-3 py-1 bg-black/40 backdrop-blur-md rounded-full w-max border border-white/10 shadow-lg">
          <svg className="w-3 h-3 text-white animate-spin" style={{ animationDuration: '3s' }} fill="currentColor" viewBox="0 0 24 24">
            <path d="M12 3v10.55c-.59-.34-1.27-.55-2-.55-2.21 0-4 1.79-4 4s1.79 4 4 4 4-1.79 4-4V7h4V3h-6z" />
          </svg>
          <span className="text-xs text-white uppercase tracking-widest font-bold">Future Original Sound</span>
        </div>
      </div>

      {/* Right Sidebar (Actions) */}
      <div className="absolute right-4 bottom-24 flex flex-col items-center gap-6 z-20 pointer-events-auto">
        <button type="button" className="flex flex-col items-center group" onClick={() => setIsLiked(!isLiked)}>
          <div className="w-12 h-12 bg-black/40 backdrop-blur-md rounded-full flex items-center justify-center border border-white/10 shadow-lg group-hover:bg-black/60 transition-all">
            <Heart className="w-6 h-6 transition-colors" fill={isLiked ? '#ef4444' : 'none'} color={isLiked ? '#ef4444' : 'white'} />
          </div>
          <span className="text-white text-[10px] font-bold mt-1 drop-shadow-md">
            {typeof reel.likes === 'number' ? (isLiked ? reel.likes + 1 : reel.likes) : reel.likes}
          </span>
        </button>

        <button type="button" className="flex flex-col items-center group">
          <div className="w-12 h-12 bg-black/40 backdrop-blur-md rounded-full flex items-center justify-center border border-white/10 shadow-lg group-hover:bg-black/60 transition-all">
            <MessageCircle className="w-6 h-6 text-white" fill="white" />
          </div>
          <span className="text-white text-[10px] font-bold mt-1 drop-shadow-md">{reel.comments}</span>
        </button>

        <button
          type="button"
          onClick={() => {
            if (navigator.share) {
              navigator.share({ title: reel.player, text: reel.description, url: window.location.href }).catch(() => {});
            }
          }}
          className="flex flex-col items-center group"
        >
          <div className="w-12 h-12 bg-black/40 backdrop-blur-md rounded-full flex items-center justify-center border border-white/10 shadow-lg group-hover:bg-black/60 transition-all">
            <Share2 className="w-6 h-6 text-white" />
          </div>
          <span className="text-white text-[10px] font-bold mt-1 drop-shadow-md">Ulaşiş</span>
        </button>
      </div>
    </div>
  );
};

export default function ReelsPage() {
  const [reels, setReels] = useState(FALLBACK_REELS);
  const [activeIndex, setActiveIndex] = useState(0);
  const [isMuted, setIsMuted] = useState(true);
  const containerRef = useRef(null);

  useEffect(() => {
    fetch(`${API_URL}/api/reels`)
      .then((res) => (res.ok ? res.json() : []))
      .then((data) => {
        if (Array.isArray(data) && data.length > 0) {
          setReels([...data, ...FALLBACK_REELS]);
        }
      })
      .catch(() => {});
  }, []);

  useEffect(() => {
    const handleScroll = () => {
      if (containerRef.current) {
        const index = Math.round(containerRef.current.scrollTop / window.innerHeight);
        setActiveIndex(index);
      }
    };

    const container = containerRef.current;
    if (container) {
      container.addEventListener('scroll', handleScroll);
      return () => container.removeEventListener('scroll', handleScroll);
    }
  }, []);

  return (
    <div
      ref={containerRef}
      className="w-full h-[100dvh] bg-black overflow-y-scroll snap-y snap-mandatory scrollbar-hide text-stone-200"
    >
      {reels.map((reel, index) => (
        <ReelItem
          key={reel.id}
          reel={reel}
          isActive={index === activeIndex}
          isMuted={isMuted}
          onToggleMute={() => setIsMuted((m) => !m)}
        />
      ))}
    </div>
  );
}
