import { Droplets, ReceiptText, Waves, MessageSquareWarning, ChevronRight } from "lucide-react";
import type { LanguageCode } from "@contracts/schema";
import styles from "./ResidentActions.module.css";

const labels: Record<LanguageCode, string[]> = {
  en: ["What do you need help with?", "My tap water", "A high bill", "Flood history", "Report an issue"],
  es: ["¿En qué necesita ayuda?", "Agua del grifo", "Factura alta", "Inundaciones pasadas", "Reportar un problema"],
  "zh-Hans": ["您需要什么帮助？", "自来水", "水费过高", "积水历史", "报告问题"],
  ar: ["كيف نساعدك؟", "مياه الصنبور", "فاتورة مرتفعة", "سجل الفيضانات", "الإبلاغ عن مشكلة"],
  ur: ["آپ کو کس چیز میں مدد چاہیے؟", "نل کا پانی", "زیادہ بل", "سیلاب کی تاریخ", "مسئلہ رپورٹ کریں"],
  fr: ["Besoin d’aide ?", "Eau du robinet", "Facture élevée", "Inondations passées", "Signaler un problème"],
  ru: ["Чем помочь?", "Вода из крана", "Высокий счёт", "История затоплений", "Сообщить о проблеме"],
  bn: ["কী সাহায্য প্রয়োজন?", "কলের পানি", "অতিরিক্ত বিল", "বন্যার ইতিহাস", "সমস্যা জানান"],
  ht: ["Ki èd ou bezwen?", "Dlo tiyo", "Bòdwo ki wo", "Istwa inondasyon", "Rapòte yon pwoblèm"],
  ko: ["무엇을 도와드릴까요?", "수돗물", "높은 요금", "침수 기록", "문제 신고"],
  pl: ["W czym pomóc?", "Woda z kranu", "Wysoki rachunek", "Historia podtopień", "Zgłoś problem"],
};
const actions = [["water", Droplets], ["leak", ReceiptText], ["flood", Waves], ["triage311", MessageSquareWarning]] as const;
export type Action = typeof actions[number][0];

export function ResidentActions({language, choose}: {language: LanguageCode; choose: (action: Action) => void}) {
  const [title, ...items] = labels[language];
  return <section className={styles.wrap}>
    <h2>{title}</h2>
    <div>{actions.map(([action, Icon], i) =>
      <button key={action} onClick={() => choose(action)}>
        <Icon size={20} aria-hidden />
        {items[i]}
        <ChevronRight size={15} aria-hidden />
      </button>)}</div>
  </section>;
}
