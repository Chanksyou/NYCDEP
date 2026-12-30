import type { LanguageCode } from "@contracts/schema";

export interface LanguageOption {
  code: LanguageCode;
  shortLabel: string;
  nativeName: string;
  dir: "ltr" | "rtl";
}

export const LL30_LANGUAGES: readonly LanguageOption[] = [
  { code: "en", shortLabel: "EN", nativeName: "English", dir: "ltr" },
  { code: "es", shortLabel: "ES", nativeName: "Español", dir: "ltr" },
  { code: "zh-Hans", shortLabel: "中文", nativeName: "简体中文", dir: "ltr" },
  { code: "ru", shortLabel: "RU", nativeName: "Русский", dir: "ltr" },
  { code: "bn", shortLabel: "BN", nativeName: "বাংলা", dir: "ltr" },
  { code: "ht", shortLabel: "HT", nativeName: "Kreyòl Ayisyen", dir: "ltr" },
  { code: "ko", shortLabel: "KO", nativeName: "한국어", dir: "ltr" },
  { code: "ar", shortLabel: "عربي", nativeName: "العربية", dir: "rtl" },
  { code: "ur", shortLabel: "اردو", nativeName: "اردو", dir: "rtl" },
  { code: "fr", shortLabel: "FR", nativeName: "Français", dir: "ltr" },
  { code: "pl", shortLabel: "PL", nativeName: "Polski", dir: "ltr" },
] as const;

export function getLanguageMeta(code: LanguageCode): LanguageOption {
  return LL30_LANGUAGES.find((l) => l.code === code) ?? LL30_LANGUAGES[0];
}

export interface UiStrings {
  prototypeNotice: string;
  searchPlaceholder: string;
  trustButton: string;
  tabOverview: string;
  tabEligibility: string;
  tabAskDep: string;
  tapWater: string;
  leadPipe: string;
  freeTestKit: string;
  neighborhoodAssets: string;
  floodNet: string;
  catchBasins: string;
  rainGardens: string;
  askPlaceholder: string;
  mobileOverview: string;
  mobileMap: string;
  buildingDetails: string;
  ejnycBadge: string;
}

const EN_STRINGS: UiStrings = {
  prototypeNotice: "Independent NYC DEP Civic Prototype",
  searchPlaceholder: "Search NYC address (e.g. 450 Union St, Brooklyn)",
  trustButton: "Trust & Data",
  tabOverview: "Overview",
  tabEligibility: "Check Eligibility",
  tabAskDep: "Ask DEP",
  tapWater: "Tap Water",
  leadPipe: "Lead Pipe",
  freeTestKit: "Free Test Kit",
  neighborhoodAssets: "Neighborhood Water Assets",
  floodNet: "FloodNet",
  catchBasins: "Catch Basins",
  rainGardens: "Rain Gardens",
  askPlaceholder: "Ask about water bills, lead kits, flooding, or permits…",
  mobileOverview: "Overview",
  mobileMap: "Map",
  buildingDetails: "Building & BBL details",
  ejnycBadge: "EJNYC Area",
};

const TRANSLATIONS: Partial<Record<LanguageCode, Partial<UiStrings>>> = {
  es: {
    prototypeNotice: "Prototipo Cívico Independiente NYC DEP",
    searchPlaceholder: "Buscar dirección de NYC (ej. 450 Union St, Brooklyn)",
    trustButton: "Confianza y Datos",
    tabOverview: "Resumen",
    tabEligibility: "Elegibilidad",
    tabAskDep: "Preguntar a DEP",
    tapWater: "Agua Potable",
    leadPipe: "Tubería de Plomo",
    freeTestKit: "Kit Gratis",
    neighborhoodAssets: "Infraestructura Hídrica Local",
    floodNet: "FloodNet",
    catchBasins: "Sumideros",
    rainGardens: "Jardines de Lluvia",
    askPlaceholder: "Pregunte sobre facturas, plomo, inundaciones o permisos…",
    mobileOverview: "Resumen",
    mobileMap: "Mapa",
    buildingDetails: "Detalles del edificio y BBL",
    ejnycBadge: "Área EJNYC",
  },
  "zh-Hans": {
    prototypeNotice: "独立 NYC DEP 市政原型",
    searchPlaceholder: "搜索纽约市地址（例如 450 Union St, Brooklyn）",
    trustButton: "信任与数据",
    tabOverview: "概览",
    tabEligibility: "资格查询",
    tabAskDep: "咨询 DEP",
    tapWater: "自来水水质",
    leadPipe: "铅制水管",
    freeTestKit: "免费检测包",
    neighborhoodAssets: "社区水务设施",
    floodNet: "FloodNet",
    catchBasins: "雨水井",
    rainGardens: "雨水花园",
    askPlaceholder: "咨询水费账单、铅管检测、防洪或施工许可…",
    mobileOverview: "概览",
    mobileMap: "地图",
    buildingDetails: "建筑与 BBL 详情",
    ejnycBadge: "EJNYC 重点区",
  },
  ar: {
    prototypeNotice: "نموذج مدني مستقل لمياه نيويورك",
    searchPlaceholder: "ابحث عن عنوان في نيويورك (مثل 450 Union St)",
    trustButton: "الثقة والبيانات",
    tabOverview: "نظرة عامة",
    tabEligibility: "فحص الأهلية",
    tabAskDep: "اسأل DEP",
    tapWater: "مياه الصنبور",
    leadPipe: "أنابيب الرصاص",
    freeTestKit: "طقم فحص مجاني",
    neighborhoodAssets: "مرافق المياه في الحي",
    floodNet: "مستشعرات الفيضانات",
    catchBasins: "مصارف الأمطار",
    rainGardens: "حدائق الأمطار",
    askPlaceholder: "اسأل عن الفواتير أو الرصاص أو الفيضانات…",
    mobileOverview: "نظرة عامة",
    mobileMap: "الخريطة",
    buildingDetails: "تفاصيل المبنى و BBL",
    ejnycBadge: "منطقة EJNYC",
  },
  ur: {
    prototypeNotice: "آزاد NYC DEP شہری پروٹوٹائپ",
    searchPlaceholder: "نیویارک کا پتہ تلاش کریں (مثلاً 450 Union St)",
    trustButton: "اعتماد اور ڈیٹا",
    tabOverview: "جائزہ",
    tabEligibility: "اہلیت چیک کریں",
    tabAskDep: "DEP سے پوچھیں",
    tapWater: "نل کا پانی",
    leadPipe: "سیسے کا پائپ",
    freeTestKit: "مفت ٹیسٹ کٹ",
    neighborhoodAssets: "محلے کے آبی اثاثے",
    floodNet: "فلڈ نیٹ",
    catchBasins: "برساتی نالیاں",
    rainGardens: "رین گارڈنز",
    askPlaceholder: "بل، سیسہ، سیلاب یا پرمٹ کے بارے میں پوچھیں…",
    mobileOverview: "جائزہ",
    mobileMap: "نقشہ",
    buildingDetails: "عمارت اور BBL تفصیلات",
    ejnycBadge: "EJNYC علاقہ",
  },
  fr: {
    prototypeNotice: "Prototype Civique Indépendant NYC DEP",
    searchPlaceholder: "Rechercher une adresse à NYC…",
    trustButton: "Confiance & Données",
    tabOverview: "Aperçu",
    tabEligibility: "Éligibilité",
    tabAskDep: "Demander au DEP",
    tapWater: "Eau du Robinet",
    leadPipe: "Conduite en Plomb",
    freeTestKit: "Kit Gratuit",
    neighborhoodAssets: "Infrastructures Hydriques",
    mobileOverview: "Aperçu",
    mobileMap: "Carte",
  },
  ru: {
    trustButton: "Доверие и данные",
    tabOverview: "Обзор",
    tabEligibility: "Право на льготы",
    tabAskDep: "Спросить DEP",
    tapWater: "Качество воды",
    leadPipe: "Свинцовые трубы",
    mobileOverview: "Обзор",
    mobileMap: "Карта",
  },
  ko: {
    trustButton: "신뢰 및 데이터",
    tabOverview: "개요",
    tabEligibility: "자격 확인",
    tabAskDep: "DEP 문의",
    tapWater: "수돗물 수질",
    leadPipe: "납 수도관",
    mobileOverview: "개요",
    mobileMap: "지도",
  },
};

export function getUiStrings(code: LanguageCode): UiStrings {
  return { ...EN_STRINGS, ...(TRANSLATIONS[code] ?? {}) };
}
