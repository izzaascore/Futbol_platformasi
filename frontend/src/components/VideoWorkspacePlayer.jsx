import React, { useState, useEffect } from 'react';
import {
  Play, ChevronLeft, ChevronRight, Video, Clock, CheckCircle2,
  XCircle, ExternalLink, ListVideo, Check, X, Sparkles
} from 'lucide-react';
import { API_URL } from '../config';
import { resolveVideoUrl, isExternalPageVideo } from '../utils/videoUtils';

function getStatusMeta(status) {
  const s = String(status || '').toLowerCase();
  if (s === 'approved' || s === 'tasdiqlangan') {
    return {
      label: 'Tasdiqlangan',
      badgeClass: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
      Icon: CheckCircle2,
    };
  }
  if (s === 'rejected' || s === 'rad_etilgan') {
    return {
      label: 'Rad etilgan',
      badgeClass: 'bg-red-500/15 text-red-400 border-red-500/30',
      Icon: XCircle,
    };
  }
  if (s === 'pending' || s === 'tekshiruvda') {
    return {
      label: 'Tekşiruvda',
      badgeClass: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
      Icon: Clock,
    };
  }
  return null;
}

export default function VideoWorkspacePlayer({
  items = [],
  activeIndex: controlledIndex,
  onSelectIndex,
  mode = 'video', // 'video' | 'drill'
  playlistTitle = "Videolar rõyxati",
  emptyTitle = "Hozirça videolar yõq",
  emptySubtitle = "Yangi video yuklang, şunda bu yerda kõriş mumkin bõladi.",
  extraActionSlot = null,
}) {
  const [internalIndex, setInternalIndex] = useState(0);
  const [playbackError, setPlaybackError] = useState(false);

  const isControlled = typeof controlledIndex === 'number';
  const currentIndex = isControlled ? controlledIndex : internalIndex;
  const safeIndex = items.length > 0 ? Math.min(Math.max(0, currentIndex), items.length - 1) : 0;
  const activeItem = items[safeIndex] || null;

  const setIndex = (nextIdx) => {
    setPlaybackError(false);
    if (onSelectIndex) onSelectIndex(nextIdx);
    if (!isControlled) setInternalIndex(nextIdx);
  };

  useEffect(() => {
    setPlaybackError(false);
  }, [activeItem?.id, safeIndex]);

  if (!items || items.length === 0) {
    return (
      <div className="bg-white/[0.02] border border-white/10 border-dashed rounded-2xl p-10 text-center flex flex-col items-center justify-center min-h-[260px]">
        <div className="w-14 h-14 rounded-2xl bg-white/5 border border-white/10 flex items-center justify-center mb-4">
          <Video className="w-7 h-7 text-amber-500" />
        </div>
        <h4 className="font-heading font-black text-base sm:text-lg text-white uppercase tracking-wide mb-2">
          {emptyTitle}
        </h4>
        <p className="text-stone-400 text-xs max-w-md leading-relaxed">
          {emptySubtitle}
        </p>
      </div>
    );
  }

  const rawUrl = activeItem?.video_url || activeItem?.url || activeItem?.file_path || activeItem?.animation_url || '';
  const isRealVideoUrl = rawUrl && !rawUrl.endsWith('.gif');
  const playableUrl = isRealVideoUrl
    ? resolveVideoUrl(rawUrl, API_URL) || activeItem?.localUrl || ''
    : activeItem?.localUrl || '';
  const isExternal = isExternalPageVideo(playableUrl);
  const activeStatus = getStatusMeta(activeItem?.status);

  return (
    <div className="grid grid-cols-1 lg:grid-cols-12 gap-5 text-left">
      {/* Main Stage (Mohirdev Praktikum Style Left/Top Screen) */}
      <div className="lg:col-span-8 flex flex-col bg-[#080808] border border-white/10 rounded-2xl overflow-hidden shadow-2xl">
        <div className="aspect-video w-full bg-black relative flex items-center justify-center border-b border-white/10">
          {mode === 'drill' && (!playableUrl || rawUrl.endsWith('.gif')) ? (
            <div className="w-full h-full flex flex-col items-center justify-center bg-gradient-to-br from-stone-900 via-[#070707] to-black p-6 text-center relative overflow-hidden">
              <div className="w-16 h-16 rounded-full bg-amber-500/20 border border-amber-500/40 flex items-center justify-center mb-3">
                <Sparkles className="w-8 h-8 text-amber-400" />
              </div>
              <span className="text-[10px] font-bold uppercase tracking-widest text-amber-400 mb-1">
                Maşq kõrsatmasi
              </span>
              <h4 className="font-heading font-black text-xl sm:text-2xl text-white uppercase max-w-md">
                {activeItem?.title}
              </h4>
            </div>
          ) : isExternal ? (
            <a
              href={playableUrl}
              target="_blank"
              rel="noreferrer"
              className="flex flex-col items-center justify-center gap-3 p-6 text-center hover:opacity-90 transition"
            >
              <div className="w-14 h-14 rounded-2xl bg-amber-500/20 border border-amber-500/40 flex items-center justify-center text-amber-400">
                <ExternalLink className="w-7 h-7" />
              </div>
              <div className="text-sm font-bold text-white">Taşqi havoladagi video</div>
              <span className="px-4 py-2 rounded-xl bg-white text-black text-xs font-black uppercase tracking-wider">
                Videoni oçiş
              </span>
            </a>
          ) : !playbackError && playableUrl ? (
            <video
              key={playableUrl}
              src={playableUrl}
              controls
              playsInline
              preload="metadata"
              onError={() => setPlaybackError(true)}
              className="w-full h-full object-contain bg-black"
            />
          ) : (
            <div className="text-center p-8 text-stone-400 text-xs space-y-2">
              <Video className="w-12 h-12 mx-auto text-stone-600" />
              <p className="font-semibold text-stone-300">
                Video fayli topilmadi yoki brauzer bu formatni oça olmadi.
              </p>
              {playableUrl && (
                <a
                  href={playableUrl}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1.5 text-amber-400 underline text-xs mt-1"
                >
                  <ExternalLink className="w-3.5 h-3.5" /> Tõğridan-tõğri havolani oçiş
                </a>
              )}
            </div>
          )}
        </div>

        {/* Control Bar + Details Under Player */}
        <div className="p-4 sm:p-5 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-3 pb-3 border-b border-white/10">
            <div className="flex flex-wrap items-center gap-2">
              <span className="px-2.5 py-1 rounded-lg bg-white/5 border border-white/10 text-[11px] font-mono font-bold text-stone-300">
                {safeIndex + 1} / {items.length}
              </span>
              {activeItem?.duration && (
                <span className="px-2.5 py-1 rounded-lg bg-amber-500/10 border border-amber-500/20 text-[11px] font-mono font-bold text-amber-400">
                  {activeItem.duration}
                </span>
              )}
              {activeStatus && (
                <span className={`inline-flex items-center gap-1 px-2.5 py-1 rounded-lg border text-[10px] font-bold uppercase tracking-wider ${activeStatus.badgeClass}`}>
                  <activeStatus.Icon className="w-3 h-3" />
                  {activeStatus.label}
                </span>
              )}
            </div>

            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setIndex(Math.max(0, safeIndex - 1))}
                disabled={safeIndex === 0}
                className="px-3 py-2 rounded-xl bg-white/5 hover:bg-white/10 disabled:opacity-35 disabled:cursor-not-allowed border border-white/10 text-xs font-bold text-white flex items-center gap-1 transition"
              >
                <ChevronLeft className="w-4 h-4" /> Oldingi video
              </button>
              <button
                type="button"
                onClick={() => setIndex(Math.min(items.length - 1, safeIndex + 1))}
                disabled={safeIndex >= items.length - 1}
                className="px-3 py-2 rounded-xl bg-amber-500 hover:bg-amber-400 disabled:opacity-35 disabled:cursor-not-allowed text-black text-xs font-black flex items-center gap-1 transition"
              >
                Keyingi video <ÇevronRight className="w-4 h-4" />
              </button>
            </div>
          </div>

          <div>
            <h3 className="font-heading font-black text-base sm:text-lg text-white leading-snug">
              {activeItem?.title || 'Video'}
            </h3>
            {activeItem?.description && activeItem.description !== activeItem.title && (
              <p className="text-xs text-stone-400 mt-1.5 leading-relaxed">
                {activeItem.description}
              </p>
            )}
          </div>

          {mode === 'drill' && (activeItem?.dos || activeItem?.donts) && (
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 pt-1">
              {activeItem.dos && (
                <div className="bg-emerald-500/5 border border-emerald-500/20 p-3.5 rounded-xl">
                  <h4 className="text-[10px] font-bold text-emerald-400 uppercase tracking-widest mb-1.5 flex items-center gap-1.5">
                    <Check className="w-3.5 h-3.5" /> Tõğri bajariş
                  </h4>
                  <p className="text-xs text-stone-300 leading-relaxed">{activeItem.dos}</p>
                </div>
              )}
              {activeItem.donts && (
                <div className="bg-red-500/5 border border-red-500/20 p-3.5 rounded-xl">
                  <h4 className="text-[10px] font-bold text-red-400 uppercase tracking-widest mb-1.5 flex items-center gap-1.5">
                    <X className="w-3.5 h-3.5" /> Yõl qõymang
                  </h4>
                  <p className="text-xs text-stone-300 leading-relaxed">{activeItem.donts}</p>
                </div>
              )}
            </div>
          )}

          {extraActionSlot && <div className="pt-2">{extraActionSlot(activeItem, safeIndex)}</div>}
        </div>
      </div>

      {/* Right/Bottom Playlist Panel */}
      <div className="lg:col-span-4 bg-stone-950/70 border border-white/10 rounded-2xl p-4 flex flex-col">
        <div className="flex items-center justify-between gap-2 pb-3 mb-3 border-b border-white/10">
          <div className="flex items-center gap-2 text-xs font-black uppercase tracking-wider text-white">
            <ListVideo className="w-4 h-4 text-amber-400" />
            <span>{playlistTitle}</span>
          </div>
          <span className="text-[11px] font-mono text-stone-400">{items.length} ta</span>
        </div>

        <div className="space-y-2 max-h-[430px] overflow-y-auto pr-1">
          {items.map((item, idx) => {
            const isSelected = idx === safeIndex;
            const st = getStatusMeta(item.status);
            return (
              <button
                key={item.id || idx}
                type="button"
                onClick={() => setIndex(idx)}
                className={`w-full text-left p-3 rounded-xl border transition-all flex items-start gap-3 ${
                  isSelected
                    ? 'bg-amber-500/15 border-amber-500/60 shadow-sm'
                    : 'bg-white/[0.02] border-white/10 hover:bg-white/[0.06] hover:border-white/25'
                }`}
              >
                <div
                  className={`w-8 h-8 rounded-lg flex items-center justify-center flex-shrink-0 text-xs font-black ${
                    isSelected ? 'bg-amber-500 text-black' : 'bg-stone-800 text-stone-300'
                  }`}
                >
                  {isSelected ? <Play className="w-4 h-4 fill-black" /> : idx + 1}
                </div>

                <div className="flex-1 min-w-0">
                  <div className={`text-xs font-bold leading-snug line-clamp-2 ${isSelected ? 'text-amber-300' : 'text-white'}`}>
                    {item.title || `Video #${idx + 1}`}
                  </div>
                  <div className="flex flex-wrap items-center gap-2 mt-1.5 text-[10px]">
                    {item.duration && (
                      <span className="text-stone-400 font-mono">{item.duration}</span>
                    )}
                    {st && (
                      <span className={`px-1.5 py-0.5 rounded border text-[9px] font-bold uppercase ${st.badgeClass}`}>
                        {st.label}
                      </span>
                    )}
                    {isSelected && (
                      <span className="text-amber-400 font-bold">Kõrilmoqda</span>
                    )}
                  </div>
                </div>
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
}
