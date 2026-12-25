import React from 'react';
import { Clock3, MapPin, Shield, Target, Trophy, Users } from 'lucide-react';

const iconMap = {
  football: (props) => (
    <svg {...props} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <circle cx="12" cy="12" r="9" />
      <path d="m12 7 4 3-1.5 5h-5L8 10l4-3Z" />
      <path d="M12 7V3M16 10l5-2M14.5 15l3.5 4M9.5 15l-3.5 4M8 10l-5-2" />
    </svg>
  ),
  pitch: (props) => (
    <svg {...props} viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
      <rect x="3" y="4" width="18" height="16" rx="1" />
      <path d="M12 4v16M3 12h18" />
      <circle cx="12" cy="12" r="3" />
      <path d="M3 8h3v8H3M21 8h-3v8h3" />
    </svg>
  ),
  stadium: MapPin,
  team: Users,
  trophy: Trophy,
  scout: Target,
  shield: Shield,
  timer: Clock3,
};

export default function FootballIcon({ name = 'football', size = 20, className = '', label }) {
  const Icon = iconMap[name] || iconMap.football;
  return (
    <Icon
      width={size}
      height={size}
      className={className}
      aria-hidden={label ? undefined : 'true'}
      role={label ? 'img' : undefined}
      aria-label={label || undefined}
    />
  );
}
