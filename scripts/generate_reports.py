import json
import os
import sys
from collections import defaultdict

sys.stdout.reconfigure(encoding="utf-8")

OUT_DIR = r"C:\Users\hsnks\.gemini\antigravity\scratch\2027-yks-kazanim-rehberi"
DATA_DIR = os.path.join(OUT_DIR, "data")


def load_json(name):
    with open(os.path.join(DATA_DIR, name), "r", encoding="utf-8") as f:
        return json.load(f)


def build_summary_md(subjects, kazanimlar):
    lines = [
        "# 2027 YKS (TYT – AYT – YDT) Tüm Dersler Konu ve Kazanım Özeti",
        "",
        "> **Kaynak:** MEB Talim ve Terbiye Kurulu Başkanlığı — *ÖSYM Tarafından 2027 Yılında Gerçekleştirilecek TYT, AYT ve YDT Sınavlarına Esas Derslere Ait Kazanım ve Açıklamalar* (556 sayfa, 17 Aralık 2026).",
        "",
        "## 1. Genel Bakış Tablosu (18 Ders)",
        "",
        "| # | Ders | Sınav Grubu | Sayfa Aralığı | Ünite / Tema | Ayrıştırılan Kazanım | Kapsam Kısıtı |",
        "| :-: | :--- | :--- | :---: | :---: | :---: | :---: |",
    ]
    total_k = sum(s["kazanim_count"] for s in subjects)
    total_c = sum(s["constraint_count"] for s in subjects)
    for idx, s in enumerate(subjects, 1):
        lines.append(
            f"| {idx} | **{s['subject']}** | {s['exam_group']} | {s['page_start']}–{s['page_end']} | {len(s['units'])} | {s['kazanim_count']} | {s['constraint_count']} |"
        )
    lines.append(f"| — | **TOPLAM** | **TYT / AYT / YDT** | **1–556** | — | **{total_k}** | **{total_c}** |")
    lines.append("")
    lines.append(
        "> [!NOTE]\n"
        "> - **YDT Yabancı Diller (Almanca, Fransızca, Rusça):** Bu bölümler MEB'in CEFR (A1–B2) dil düzeyi çerçeve programları formatında (kodlu kazanım yerine dil becerisi matrisleri olarak) yer almaktadır.\n"
        "> - **Arapça (s. 355–475):** PDF içerisindeki Arapça metinler eski tip gömülü font kodlaması kullandığından düz metin çıkarımı sınırlıdır; doğrudan PDF sayfalarından incelenmesi önerilir."
    )
    lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("## 2. Ders Bazlı Ünite ve Konu Dökümü")
    lines.append("")

    kaz_by_subj = defaultdict(list)
    for k in kazanimlar:
        kaz_by_subj[k["subject"]].append(k)

    for s in subjects:
        name = s["subject"]
        lines.append(f"### {name} ({s['exam_group']} · s. {s['page_start']}–{s['page_end']})")
        lines.append("")
        if s["units"]:
            by_grade = defaultdict(list)
            for u in s["units"]:
                by_grade[u["grade"]].append(u)
            for g, ulist in by_grade.items():
                lines.append(f"**{g}:**")
                for u in ulist:
                    lines.append(f"- {u['unit']} *(s. {u['page']})*")
                lines.append("")
        else:
            if name in ("Almanca", "Fransızca", "Rusça"):
                lines.append(
                    f"- CEFR **A1–A2–B1–B2** dil yeterlilik seviyeleri (Dinleme, Okuma, Konuşma, Yazma ve Dilbilgisi yapıları) — PDF s. {s['page_start']}–{s['page_end']}."
                )
            elif name == "Arapça":
                lines.append(
                    f"- 9–12. sınıf Arapça öğretim programı (PDF s. {s['page_start']}–{s['page_end']}; eski tip font kodlaması nedeniyle metin çıkarımı sınırlıdır)."
                )
            else:
                lines.append(f"- Toplam {s['kazanim_count']} kazanım — detaylar `data/yks_2027_kazanimlar.csv` dosyasında yer almaktadır.")
            lines.append("")

    out_path = os.path.join(OUT_DIR, "01_tum_dersler_konu_ve_kazanim_ozeti.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return out_path


def build_constraints_md(subjects, constraints):
    by_subj = defaultdict(list)
    for c in constraints:
        by_subj[c["subject"]].append(c)

    lines = [
        "# 2027 YKS Sınav Kapsamı Kısıtları ve Kapsam Dışı Bırakılanlar Raporu",
        "",
        "> Bu rapor, 556 sayfalık resmi MEB/TTKB 2027 YKS kılavuzunda geçen **\"yer verilmez, girilmez, dâhil değildir, yapılmaz, değinilmez, hesaplanmaz, türetilmez, sınırlıdır, en fazla, sadece\"** gibi tüm kapsam sınırlarını ders, sınıf, ünite ve sayfa numarasıyla birlikte listeler.",
        "",
        f"**Toplam Tespit Edilen Kısıt / Kapsam Sınırı:** `{len(constraints)}` madde",
        "",
        "## Hızlı Özet (En Çok Kapsam Kısıtı İçeren Dersler)",
        "",
        "| Ders | Kısıt Sayısı | Öne Çıkan Odak |",
        "| :--- | :---: | :--- |",
    ]

    sorted_subjs = sorted(
        [(s["subject"], len(by_subj[s["subject"]])) for s in subjects if by_subj[s["subject"]]],
        key=lambda x: -x[1],
    )
    focus_map = {
        "Fizik": "Matematiksel hesaplama, formül türetme ve karmaşık işlem yasakları",
        "Matematik": "İşlem/derece sınırları, ispat ve özel fonksiyon kısıtları",
        "Kimya": "Formül ezberi, ileri hesaplama ve istisna tepkime kısıtları",
        "Biyoloji": "Kimyasal formül, detaylı moleküler mekanizma ve sınıflandırma sınırları",
        "Din Kültürü ve Ahlak Bilgisi": "Kavramsal derinlik ve mezhep/yorum kapsamı",
        "Türk Dili ve Edebiyatı": "Aruz kalıbı buldurma ve detaylı dil bilgisi kısıtları",
        "Coğrafya": "Gerçek alan hesaplaması ve ölçek/projeksiyon sınırları",
        "Tarih": "Kronolojik ve siyasi detay kapsamı",
    }
    for sname, cnt in sorted_subjs:
        lines.append(f"| **{sname}** | {cnt} | {focus_map.get(sname, 'Kapsam ve sınır açıklamaları')} |")

    lines.append("")
    lines.append("---")
    lines.append("")

    for sname, cnt in sorted_subjs:
        lines.append(f"## {sname} ({cnt} madde)")
        lines.append("")
        items = by_subj[sname]
        for idx, c in enumerate(items, 1):
            badge = "🚫 Kapsam Dışı" if c["type"] == "Kapsam Dışı / Yasak" else "⚠️ Kapsam Sınırı"
            lines.append(f"{idx}. **{badge}** *(s. {c['page']} · {c['grade']} · {c['unit']})*")
            lines.append(f"   > {c['text']}")
        lines.append("")

    out_path = os.path.join(OUT_DIR, "02_sinav_kapsami_kisitlari.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return out_path


def build_tracker_and_plan_md(subjects):
    subj_map = {s["subject"]: s for s in subjects}

    def render_units(subj_name, grade_filter=None):
        s = subj_map.get(subj_name)
        if not s or not s["units"]:
            return [f"- [ ] {subj_name} (PDF s. {s['page_start']}–{s['page_end']})"] if s else []
        out = []
        for u in s["units"]:
            if grade_filter and u["grade"] not in grade_filter:
                continue
            out.append(f"- [ ] **{u['grade']}** — {u['unit']} *(s. {u['page']})*")
        return out

    lines = [
        "# 2027 YKS Konu Takip Listesi ve 24 Haftalık Çalışma Planı",
        "",
        "> **Başlangıç Referansı:** Aralık 2026 Sonu → **Hedef:** Haziran 2027 YKS (24 Hafta)",
        "> Tüm maddeler doğrudan MEB 2027 YKS kazanım kılavuzundaki resmi ünitelerden üretilmiştir.",
        "",
        "---",
        "",
        "## 1. 24 Haftalık Makro Çalışma Yol Haritası",
        "",
        "| Faz | Hafta Aralığı | Ana Hedef | Haftalık Deneme & Tekrar |",
        "| :--- | :---: | :--- | :--- |",
        "| **Faz 1: TYT Temel İnşa** | 1–8. Hafta | TYT Türkçe (Okuma/Dil Bilgisi), TYT Matematik (9–10. Sınıf), TYT Fen & Sosyal temel üniteleri | Haftada 1 TYT Branş + 2 haftada 1 Genel TYT |",
        "| **Faz 2: AYT / YDT Derinleşme** | 9–16. Hafta | 11. ve 12. Sınıf AYT üniteleri (veya YDT okuma/kelime/gramer) + kapsam kısıtlarına göre nokta atışı çalışma | Haftada 1 Genel TYT + 1 AYT/YDT Branş |",
        "| **Faz 3: Karma Soru & Eksik Kapatma** | 17–20. Hafta | AYT zor ünitelerin tamamlanması, `02_sinav_kapsami_kisitlari.md` kontrolüyle gereksiz detayların elenmesi | Haftada 2 TYT + 2 AYT/YDT Denemesi |",
        "| **Faz 4: Sınav Provası & MEB Tekrarı** | 21–24. Hafta | Çıkmış YKS soruları, MEB kazanım testleri ve sadece yanlış defteri üzerinden hız/kondisyon | Gün aşırı tam süreli TYT + AYT/YDT provası |",
        "",
        "---",
        "",
        "## 2. TYT Konu Takip Listesi (9. ve 10. Sınıf Temeli)",
        "",
    ]

    for sname in ["Matematik", "Fizik", "Kimya", "Biyoloji", "Tarih", "Coğrafya", "Din Kültürü ve Ahlak Bilgisi", "Felsefe"]:
        items = render_units(sname, {"9. Sınıf", "10. Sınıf"})
        if items:
            lines.append(f"### TYT {sname}")
            lines.extend(items)
            lines.append("")

    lines.append("### TYT Türkçe / Türk Dili ve Edebiyatı (Okuma, Dil Bilgisi ve Metin Türleri)")
    lines.extend(render_units("Türk Dili ve Edebiyatı")[:16])
    lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("## 3. AYT Sayısal (SAY) Konu Takip Listesi (11. ve 12. Sınıf)")
    lines.append("")
    for sname in ["Matematik", "Fizik", "Kimya", "Biyoloji"]:
        items = render_units(sname, {"11. Sınıf", "12. Sınıf"})
        if items:
            lines.append(f"### AYT {sname}")
            lines.extend(items)
            lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("## 4. AYT Eşit Ağırlık (EA) & Sözel (SÖZ) Konu Takip Listesi")
    lines.append("")
    for sname, gfilt in [
        ("Tarih", {"11. Sınıf", "12. Sınıf"}),
        ("T.C. İnkılap Tarihi ve Atatürkçülük", None),
        ("Coğrafya", {"11. Sınıf", "12. Sınıf"}),
        ("Felsefe", {"11. Sınıf"}),
        ("Mantık", None),
        ("Sosyoloji", None),
        ("Psikoloji", None),
        ("Din Kültürü ve Ahlak Bilgisi", {"11. Sınıf", "12. Sınıf"}),
    ]:
        items = render_units(sname, gfilt)
        if items:
            lines.append(f"### AYT {sname}")
            lines.extend(items)
            lines.append("")

    lines.append("---")
    lines.append("")
    lines.append("## 5. YDT (Yabancı Dil Testi) Konu Takip Listesi")
    lines.append("")
    lines.append("### İngilizce (9–12. Sınıf Temaları)")
    lines.extend(render_units("İngilizce"))
    lines.append("")
    lines.append("### Diğer YDT Dilleri")
    lines.append("- [ ] Almanca — CEFR A1–B2 (s. 291–322)")
    lines.append("- [ ] Fransızca — CEFR A1–B2 (s. 323–354)")
    lines.append("- [ ] Arapça — 9–12. Sınıf Programı (s. 355–475)")
    lines.append("- [ ] Rusça — 9–12. Sınıf Programı (s. 476–556)")
    lines.append("")

    out_path = os.path.join(OUT_DIR, "03_konu_takip_listesi_ve_calisma_plani.md")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return out_path


if __name__ == "__main__":
    subjects = load_json("yks_2027_ozet.json")
    kazanimlar = load_json("yks_2027_kazanimlar.json")
    constraints = load_json("yks_2027_kisitlar.json")
    p1 = build_summary_md(subjects, kazanimlar)
    p2 = build_constraints_md(subjects, constraints)
    p3 = build_tracker_and_plan_md(subjects)
    print("Generated:")
    print(" ", p1)
    print(" ", p2)
    print(" ", p3)
