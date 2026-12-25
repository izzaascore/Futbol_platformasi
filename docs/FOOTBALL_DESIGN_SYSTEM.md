# FUTURE Football Design System

## Color tokens

Dark theme:

- Page: `#0B1120`
- Surface: `#142033`
- Elevated surface: `#1D2A40`
- Primary text: `#F1F5F9`
- Secondary text: `#94A3B8`
- Primary action: `#35D399`
- Achievement: `#F5C451`
- Error: `#EF4444`
- Information: `#60A5FA`

Light theme equivalents and focus colors are semantic variables in `frontend/src/index.css`.

## Typography

- Interface: Manrope
- Sports headings: Barlow Condensed
- Numeric data: tabular-nums
- Existing Inter weights remain available for compatibility.

## Icon system

`FootballIcon` provides a consistent wrapper for football, pitch, stadium, team, trophy, scout, shield, and timer symbols.
Interface icons continue to use Lucide; football-only symbols use one 1.8px SVG stroke system.
Icon-only controls must have `label` text or `aria-label`.

## Component direction

Reusable product components should use semantic FUTURE tokens instead of new hardcoded hex values:

- `PlayerCard`
- `PlayerRatingCard`
- `PositionBadge`
- `SkillRadar`
- `MatchScoreboard`
- `TournamentCard`
- `TeamCrest`
- `ScoutReportCard`
- `TrainingProgress`
- `AchievementCard`
- `AIAnalysisCard`
