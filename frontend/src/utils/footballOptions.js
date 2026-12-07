// O'zbekistonning barcha 14 ta hududi
export const UZ_REGIONS = [
  'Toshkent shahri',
  'Toşkent viloyati',
  'Andijon',
  'Buxoro',
  "Farğona",
  'Jizzax',
  'Xorazm',
  'Namangan',
  'Navoiy',
  'Qaşqadaryo',
  "Qoraqalpoğiston",
  'Samarqand',
  'Sirdaryo',
  'Surxondaryo',
];

// Batafsil futbol pozitsiyalari
export const FOOTBALL_POSITIONS = [
  { code: 'GK', label: 'Darvozabon (GK)', category: 'GK' },
  { code: 'CB', label: 'Markaziy himoyaçi (CB)', category: 'DF' },
  { code: 'RB', label: "Õng qanot himoyaçisi (RB)", category: 'DF' },
  { code: 'LB', label: 'Çap qanot himoyaçisi (LB)', category: 'DF' },
  { code: 'CDM', label: 'Tayanç yarim himoyaçi (CDM)', category: 'MF' },
  { code: 'CM', label: 'Markaziy yarim himoyaçi (CM)', category: 'MF' },
  { code: 'CAM', label: 'Hujumkor yarim himoyaçi (CAM)', category: 'MF' },
  { code: 'RW', label: "Õng vinger (RW)", category: 'FW' },
  { code: 'LW', label: 'Çap vinger (LW)', category: 'FW' },
  { code: 'ST', label: 'Markaziy hujumçi (ST)', category: 'FW' },
];

/**
 * Standart va yangi o'zbek alifbosi (ş/sh, ç/ch, õ/o', ğ/g') matnlarini qidiruv/filtr uchun birlashtiradi.
 */
export function foldUzbekText(value) {
  return String(value || '')
    .toLowerCase()
    .replace(/ş/g, 'sh')
    .replace(/ç/g, 'ch')
    .replace(/[õ]/g, "o'")
    .replace(/[ğ]/g, "g'")
    .replace(/[‘’ʻʼ`´]/g, "'");
}

/**
 * Har qanday pozitsiya nomidan asosiy toifani ('GK' | 'DF' | 'MF' | 'FW') aniqlaydi.
 */
export function normalizePositionCategory(pos) {
  if (!pos) return 'FW';
  const p = foldUzbekText(pos).trim();

  if (p.includes('darvoza') || /\bgk\b/.test(p) || p.includes('keeper')) return 'GK';
  if (
    p.includes('yarim') ||
    /\b(cdm|cm|cam|mf|rm|lm)\b/.test(p) ||
    p.includes('midfield') ||
    p.includes('tayanch')
  ) {
    return 'MF';
  }
  if (
    p.includes('himoya') ||
    /\b(cb|rb|lb|df|lwb|rwb)\b/.test(p) ||
    p.includes('defend')
  ) {
    return 'DF';
  }
  if (
    p.includes('hujum') ||
    p.includes('vinger') ||
    p.includes('winger') ||
    /\b(rw|lw|st|cf|fw)\b/.test(p) ||
    p.includes('forward') ||
    p.includes('striker')
  ) {
    return 'FW';
  }
  return 'FW';
}

export function matchesPositionCategory(playerPosition, filterKey) {
  const fk = foldUzbekText(filterKey || 'all').trim();
  if (!fk || fk === 'all' || fk === 'barchasi') return true;
  const cat = normalizePositionCategory(playerPosition);

  if (fk === 'fw' || fk === 'hujumchi' || fk.includes('hujum')) return cat === 'FW';
  if (fk === 'mf' || fk === 'yarimhimoyachi' || fk.includes('yarim')) return cat === 'MF';
  if (fk === 'df' || fk === 'himoyachi' || fk.includes('himoya')) return cat === 'DF';
  if (fk === 'gk' || fk === 'darvozabon' || fk.includes('darvoza')) return cat === 'GK';

  return foldUzbekText(playerPosition).includes(fk);
}

export function formatPositionLabel(pos) {
  if (!pos) return 'Hujumçi';
  const folded = foldUzbekText(pos);
  const found = FOOTBALL_POSITIONS.find(
    (item) =>
      foldUzbekText(item.label) === folded ||
      item.code.toLowerCase() === folded.trim()
  );
  if (found) return found.label;
  return pos;
}
