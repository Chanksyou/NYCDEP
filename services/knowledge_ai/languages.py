"""Local Law 30 multilingual framing templates for all 11 designated NYC languages."""

from __future__ import annotations

from dataclasses import dataclass

from dep_contracts import LanguageCode


@dataclass(frozen=True)
class LanguagePack:
    code: LanguageCode
    name: str
    rtl: bool
    answer_header: str
    rule_prefix: str
    data_prefix: str
    doc_prefix: str
    refusal_prefix: str
    handoff_note: str


LANGUAGE_PACKS: dict[LanguageCode, LanguagePack] = {
    LanguageCode.EN: LanguagePack(
        code=LanguageCode.EN,
        name="English",
        rtl=False,
        answer_header="Verified NYC DEP Guidance:",
        rule_prefix="Official Rule Determination",
        data_prefix="Address Record",
        doc_prefix="DEP Policy Reference",
        refusal_prefix="Outside NYC DEP Scope / Safety Notice:",
        handoff_note="For official assistance, contact NYC 311 or visit nyc.gov/dep.",
    ),
    LanguageCode.ES: LanguagePack(
        code=LanguageCode.ES,
        name="Español",
        rtl=False,
        answer_header="Guía verificada de NYC DEP (nombres oficiales de formularios conservados):",
        rule_prefix="Regla oficial de NYC DEP",
        data_prefix="Registro de la dirección",
        doc_prefix="Referencia oficial de DEP",
        refusal_prefix="Fuera del alcance de NYC DEP / Aviso de seguridad:",
        handoff_note="Para ayuda oficial, comuníquese con NYC 311 o visite nyc.gov/dep.",
    ),
    LanguageCode.ZH_HANS: LanguagePack(
        code=LanguageCode.ZH_HANS,
        name="简体中文",
        rtl=False,
        answer_header=(
            "经核实的 NYC DEP 官方指引"
            "（保留 ACP-5、ACP-7、HWAP、311、SWPPP 等官方名称）："
        ),
        rule_prefix="官方规则判定",
        data_prefix="地址记录",
        doc_prefix="DEP 政策参考",
        refusal_prefix="超出 NYC DEP 职责范围 / 安全提示：",
        handoff_note="如需官方协助，请联系 NYC 311 或访问 nyc.gov/dep。",
    ),
    LanguageCode.RU: LanguagePack(
        code=LanguageCode.RU,
        name="Русский",
        rtl=False,
        answer_header="Проверенное руководство NYC DEP (официальные названия форм сохранены):",
        rule_prefix="Официальное правило DEP",
        data_prefix="Данные по адресу",
        doc_prefix="Официальный источник DEP",
        refusal_prefix="Вне компетенции NYC DEP / Уведомление безопасности:",
        handoff_note="Для официальной помощи обратитесь в NYC 311 или на nyc.gov/dep.",
    ),
    LanguageCode.BN: LanguagePack(
        code=LanguageCode.BN,
        name="বাংলা",
        rtl=False,
        answer_header="যাচাইকৃত NYC DEP নির্দেশিকা (অফিশিয়াল ফর্মের নাম অপরিবর্তিত রাখা হয়েছে):",
        rule_prefix="অফিশিয়াল DEP নিয়ম",
        data_prefix="ঠিকানার তথ্য",
        doc_prefix="DEP নীতিমালা সূত্র",
        refusal_prefix="NYC DEP-এর আওতার বাইরে / নিরাপত্তা বিজ্ঞপ্তি:",
        handoff_note="সরকারি সহায়তার জন্য NYC 311-এ যোগাযোগ করুন বা nyc.gov/dep দেখুন।",
    ),
    LanguageCode.HT: LanguagePack(
        code=LanguageCode.HT,
        name="Kreyòl Ayisyen",
        rtl=False,
        answer_header="Gid verifye NYC DEP (non ofisyèl fòm yo rete menm jan an):",
        rule_prefix="Règ ofisyèl NYC DEP",
        data_prefix="Dosye adrès la",
        doc_prefix="Referans politik DEP",
        refusal_prefix="Andeyò konpetans NYC DEP / Avi sekirite:",
        handoff_note="Pou asistans ofisyèl, kontakte NYC 311 oswa vizite nyc.gov/dep.",
    ),
    LanguageCode.KO: LanguagePack(
        code=LanguageCode.KO,
        name="한국어",
        rtl=False,
        answer_header=(
            "검증된 NYC DEP 공식 안내"
            "(ACP-5, ACP-7, HWAP, 311, SWPPP 공식 양식명 유지):"
        ),
        rule_prefix="공식 DEP 규정 판정",
        data_prefix="주소 기록",
        doc_prefix="DEP 정책 참고",
        refusal_prefix="NYC DEP 관할 범위 외 / 안전 안내:",
        handoff_note="공식 지원은 NYC 311 또는 nyc.gov/dep 를 이용해 주세요.",
    ),
    LanguageCode.AR: LanguagePack(
        code=LanguageCode.AR,
        name="العربية",
        rtl=True,
        answer_header="إرشادات NYC DEP الموثقة (مع الإبقاء على أسماء النماذج الرسمية كما هي):",
        rule_prefix="قرار قاعدة DEP الرسمية",
        data_prefix="سجل العنوان",
        doc_prefix="مرجع سياسة DEP",
        refusal_prefix="خارج نطاق NYC DEP / إشعار سلامة:",
        handoff_note="للمساعدة الرسمية، اتصل بـ NYC 311 أو قم بزيارة nyc.gov/dep.",
    ),
    LanguageCode.UR: LanguagePack(
        code=LanguageCode.UR,
        name="اردو",
        rtl=True,
        answer_header="تصدیق شدہ NYC DEP رہنمائی (سرکاری فارم کے نام جوں کے توں رکھے گئے ہیں):",
        rule_prefix="سرکاری DEP قاعدہ",
        data_prefix="پتے کا ریکارڈ",
        doc_prefix="DEP پالیسی حوالہ",
        refusal_prefix="NYC DEP کے دائرہ اختیار سے باہر / حفاظتی اطلاع:",
        handoff_note="سرکاری مدد کے لیے NYC 311 سے رابطہ کریں یا nyc.gov/dep ملاحظہ کریں۔",
    ),
    LanguageCode.FR: LanguagePack(
        code=LanguageCode.FR,
        name="Français",
        rtl=False,
        answer_header="Orientation vérifiée NYC DEP (noms officiels des formulaires conservés) :",
        rule_prefix="Règle officielle NYC DEP",
        data_prefix="Dossier de l'adresse",
        doc_prefix="Référence officielle DEP",
        refusal_prefix="Hors du champ de NYC DEP / Avis de sécurité :",
        handoff_note="Pour une assistance officielle, contactez NYC 311 ou visitez nyc.gov/dep.",
    ),
    LanguageCode.PL: LanguagePack(
        code=LanguageCode.PL,
        name="Polski",
        rtl=False,
        answer_header="Zweryfikowane wytyczne NYC DEP (zachowano oficjalne nazwy formularzy):",
        rule_prefix="Oficjalna zasada NYC DEP",
        data_prefix="Dane adresu",
        doc_prefix="Źródło polityki DEP",
        refusal_prefix="Poza zakresem NYC DEP / Informacja bezpieczeństwa:",
        handoff_note=(
            "Aby uzyskać oficjalną pomoc, skontaktuj się z NYC 311 lub odwiedź nyc.gov/dep."
        ),
    ),
}


def get_language_pack(lang: LanguageCode) -> LanguagePack:
    return LANGUAGE_PACKS.get(lang, LANGUAGE_PACKS[LanguageCode.EN])
