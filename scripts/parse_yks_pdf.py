import csv
import json
import os
import re
import sys
import pymupdf

sys.stdout.reconfigure(encoding="utf-8")

PDF_PATH = r"C:\Users\hsnks\.gemini\antigravity\brain\b13de1b5-cfcd-4bca-9aee-e68ff56afae7\scratch\tytaytveydtsinav.pdf"
OUT_DIR = r"C:\Users\hsnks\.gemini\antigravity\scratch\2027-yks-kazanim-rehberi"
DATA_DIR = os.path.join(OUT_DIR, "data")
os.makedirs(DATA_DIR, exist_ok=True)

SUBJECTS = [
    ("Türk Dili ve Edebiyatı", "TYT / AYT (EA-SÖZ)", 4, 50),
    ("Din Kültürü ve Ahlak Bilgisi", "TYT / AYT (SÖZ)", 51, 73),
    ("Tarih", "TYT / AYT (EA-SÖZ)", 74, 94),
    ("T.C. İnkılap Tarihi ve Atatürkçülük", "TYT / AYT (EA-SÖZ)", 95, 103),
    ("Coğrafya", "TYT / AYT (EA-SÖZ)", 104, 116),
    ("Matematik", "TYT / AYT (SAY-EA)", 117, 147),
    ("Fizik", "TYT / AYT (SAY)", 148, 176),
    ("Kimya", "TYT / AYT (SAY)", 177, 201),
    ("Biyoloji", "TYT / AYT (SAY)", 202, 221),
    ("Felsefe", "TYT / AYT (SÖZ)", 222, 234),
    ("Mantık", "AYT (SÖZ)", 235, 237),
    ("Sosyoloji", "AYT (SÖZ)", 238, 241),
    ("Psikoloji", "AYT (SÖZ)", 242, 244),
    ("İngilizce", "YDT", 245, 290),
    ("Almanca", "YDT", 291, 322),
    ("Fransızca", "YDT", 323, 354),
    ("Arapça", "YDT", 355, 475),
    ("Rusça", "YDT", 476, 556),
]

EXCLUSION_PATTERNS = [
    r"yer verilmez",
    r"yer verilmeden",
    r"girilmez",
    r"girilmeden",
    r"d[aâ]hil de[gğ]ildir",
    r"yap[ıi]lmaz",
    r"istenmez",
    r"ele al[ıi]nmaz",
    r"verilmez",
    r"kullan[ıi]lmaz",
    r"de[gğ]inilmez",
    r"de[gğ]inilmeden",
    r"sorumlu de[gğ]ildir",
    r"hari[cç]",
    r"g[öo]sterilmez",
    r"hesaplanmaz",
    r"beklenmez",
    r"incelenmez",
    r"t[üu]retilmez",
    r"ispat[ıi]na girilmez",
]

LIMIT_PATTERNS = [
    r"s[ıi]n[ıi]rl[ıi]d[ıi]r",
    r"s[ıi]n[ıi]rl[ıi] tutulur",
    r"s[ıi]n[ıi]rl[ıi] kal[ıi]n[ıi]r",
    r"en fazla\s+\w+",
    r"sadece\s+[^.]{3,60}?(?:verilir|ele al[ıi]n[ıi]r|incelenir|yap[ıi]l[ıi]r|kullan[ıi]l[ıi]r|hesaplan[ıi]r|s[ıi]n[ıi]rl[ıi])",
    r"yaln[ıi]zca\s+[^.]{3,60}?(?:verilir|ele al[ıi]n[ıi]r|incelenir|yap[ıi]l[ıi]r|kullan[ıi]l[ıi]r|hesaplan[ıi]r|s[ıi]n[ıi]rl[ıi])",
]

EXCLUSION_RE = re.compile("|".join(EXCLUSION_PATTERNS), re.IGNORECASE)
LIMIT_RE = re.compile("|".join(LIMIT_PATTERNS), re.IGNORECASE)

GRADE_RE = re.compile(
    r"^(?:3\.2\.\d+\.\s*)?(\d{1,2})\.\s*SINIF\b|^(9th|10th|11th|12th)\s+Grade\b|^Niveaustufe\s+(A1|A2|B1|B2)|^(A1|A2|B1|B2)\s+DİL SEVİYESİ",
    re.IGNORECASE,
)

COGRAFYA_AREAS = {
    "DOĞAL SİSTEMLER",
    "BEŞERÎ SİSTEMLER",
    "BEŞERİ SİSTEMLER",
    "KÜRESEL ORTAM: BÖLGELER VE ÜLKELER",
    "ÇEVRE VE TOPLUM",
}

KAZANIM_CODE_RE = re.compile(
    r"^(?:([A-Z]\.\d+\.\s*\d+\.)|(\d{1,2}\.\d+\.\d+(?:\.\d+)?\.?)|(İTA\.\d+\.\d+\.\d+\.?)|(E\d+\.\d+\.[A-Z]\d+\.?))\s+(.+)"
)


def clean_line(line: str) -> str:
    # Remove private-use bullet icons like \uf063
    line = re.sub(r"[\uf000-\uf8ff]", "", line)
    return re.sub(r"\s+", " ", line).strip()


def is_garbled_text(text: str) -> bool:
    if not text:
        return True
    printable = sum(
        1
        for c in text
        if c.isalnum()
        or c.isspace()
        or c in ".,;:!?()[]-/%'\"çğıöşüÇĞİÖŞÜâîûÂÎÛ’‘“”–—"
    )
    return (printable / max(len(text), 1)) < 0.65


def is_standalone_header(line: str, subj_name: str) -> bool:
    if GRADE_RE.search(line) and len(line) < 110:
        return True
    if re.match(r"^(\d+\.\s*ÜNİTE|ÜNİTE\s+\d+|THEME\s+\d+)", line, re.IGNORECASE):
        return True
    if re.match(r"^(9|10|11|12)\.\d+\.\s+[A-ZÇĞİÖŞÜ]", line) and not re.match(r"^(9|10|11|12)\.\d+\.\d+", line):
        return True
    if line.upper() in COGRAFYA_AREAS:
        return True
    if line in ("Ünite Açıklaması", "Kazanım ve Açıklamaları", "Anahtar Kavramlar", "Anahtar kavramlar"):
        return True
    if line.startswith(("Anahtar kavramlar:", "Anahtar Kavramlar:", "Terimler ve Kavramlar:", "Sembol ve Gösterimler:")):
        return True
    if subj_name in ("Mantık", "Sosyoloji", "Psikoloji") and "/" in line and len(line) < 85 and not line.startswith("•"):
        return True
    if subj_name == "Türk Dili ve Edebiyatı" and re.match(r"^([A-D]\)\s+[A-ZÇĞİÖŞÜ]+|\d+\.\s+[A-ZÇĞİÖŞÜ\s/()]+)", line) and len(line) < 95:
        return True
    return False


def extract_all():
    doc = pymupdf.open(PDF_PATH)
    subjects_data = []
    all_constraints = []
    all_kazanim_rows = []
    seen_constraint_keys = set()

    for subj_name, exam_group, p_start, p_end in SUBJECTS:
        subj_entry = {
            "subject": subj_name,
            "exam_group": exam_group,
            "page_start": p_start,
            "page_end": p_end,
            "page_count": p_end - p_start + 1,
            "text_extractable": True,
            "grades": [],
            "units": [],
            "kazanim_count": 0,
            "constraint_count": 0,
        }

        current_grade = "Genel"
        current_unit = "Genel"
        seen_grades = []
        seen_units = []
        unit_set = set()
        garbled_pages = 0
        total_checked = 0

        for pno in range(p_start, p_end + 1):
            page = doc[pno - 1]
            raw = page.get_text("text")
            if len(raw.strip()) > 20:
                total_checked += 1
                if is_garbled_text(raw):
                    garbled_pages += 1
                    continue

            lines = [clean_line(l) for l in raw.splitlines()]
            lines = [l for l in lines if l and not re.fullmatch(r"\d{1,3}", l)]

            merged_lines = []
            for l in lines:
                if is_standalone_header(l, subj_name):
                    merged_lines.append(l)
                    continue
                if (
                    merged_lines
                    and not is_standalone_header(merged_lines[-1], subj_name)
                    and not re.match(
                        r"^([a-zçğıöşü]\)|[a-zçğıöşü]\.|•|-|\d+\.|[A-Z]\.\d+\.|ÜNİTE|\d+\.\s*SINIF|E\d+\.|THEME|İTA\.)",
                        l,
                    )
                    and not merged_lines[-1].endswith((".", ":", "?", "!"))
                ):
                    merged_lines[-1] = merged_lines[-1] + " " + l
                else:
                    merged_lines.append(l)

            for l in merged_lines:
                # Grade detection
                gm = GRADE_RE.search(l)
                if gm and len(l) < 110:
                    g_label = next((g for g in gm.groups() if g), None)
                    if g_label:
                        current_grade = f"{g_label}. Sınıf" if g_label.isdigit() else g_label
                        if current_grade not in seen_grades:
                            seen_grades.append(current_grade)

                # Unit detection
                new_unit = None
                if len(l) < 130:
                    if re.match(r"^(\d+\.\s*ÜNİTE|ÜNİTE\s+\d+|THEME\s+\d+)", l, re.IGNORECASE):
                        new_unit = l
                    elif re.match(r"^(9|10|11|12)\.\d+\.\s+[A-ZÇĞİÖŞÜ]", l) and not re.match(r"^(9|10|11|12)\.\d+\.\d+", l):
                        if not any(
                            l.lower().endswith(w)
                            for w in ("açıklar.", "belirler.", "tanımlar.", "kavrar.", "inceler.", "yapar.", "eder.", "irdeler.", "sorgular.", "değerlendirir.", "çözer.")
                        ):
                            new_unit = l
                    elif subj_name == "Coğrafya" and l.upper() in COGRAFYA_AREAS:
                        new_unit = l.upper()
                    elif subj_name in ("Mantık", "Sosyoloji", "Psikoloji") and "/" in l and len(l) < 85 and not l.startswith("•"):
                        new_unit = l
                    elif subj_name == "Türk Dili ve Edebiyatı" and re.match(
                        r"^([A-D]\)\s+[A-ZÇĞİÖŞÜ]+|\d+\.\s+(ŞİİR|ÖYKÜLEYİCİ|TİYATRO|BİLGİLENDİRİCİ|HİKÂYE|ROMAN|MASAL|DESTAN|BİYOGRAFİ|MEKTUP|GÜNLÜK|ANI|HABER|GEZİ|MAKALE|SOHBET|FIKRA|ELEŞTİRİ|MÜLAKAT|RÖPORTAJ|DENEME|SÖYLEV|GİRİŞ|DİL BİLGİSİ))",
                        l,
                    ):
                        new_unit = l[:95]

                if new_unit:
                    current_unit = new_unit
                    key = (current_grade, current_unit)
                    if key not in unit_set:
                        unit_set.add(key)
                        seen_units.append({"grade": current_grade, "unit": current_unit, "page": pno})

                # Kazanım detection
                km = KAZANIM_CODE_RE.match(l)
                if not km and subj_name == "T.C. İnkılap Tarihi ve Atatürkçülük":
                    m_ita = re.match(r"^(\d+\.\d+\.)\s+(.+)", l)
                    if m_ita:
                        code, text = m_ita.group(1), m_ita.group(2)
                        if len(text) > 12 and not text.isupper():
                            subj_entry["kazanim_count"] += 1
                            all_kazanim_rows.append(
                                {
                                    "subject": subj_name,
                                    "exam_group": exam_group,
                                    "grade": "12. Sınıf",
                                    "unit": current_unit,
                                    "code": code.rstrip("."),
                                    "kazanim": text,
                                    "page": pno,
                                }
                            )
                if km:
                    code = next((g for g in km.groups()[:-1] if g), "")
                    text = km.groups()[-1]
                    if len(text) > 12 and not text.isupper() and not text.startswith(("ÜNİTE", "SINIF")):
                        # Skip if this line was actually a unit header
                        if l != new_unit:
                            subj_entry["kazanim_count"] += 1
                            all_kazanim_rows.append(
                                {
                                    "subject": subj_name,
                                    "exam_group": exam_group,
                                    "grade": current_grade,
                                    "unit": current_unit,
                                    "code": code.rstrip("."),
                                    "kazanim": text,
                                    "page": pno,
                                }
                            )
                elif subj_name in ("Mantık", "Sosyoloji", "Psikoloji") and len(l) > 8 and l != new_unit and not l.isupper():
                    if not l.startswith("•"):
                        subj_entry["kazanim_count"] += 1
                        all_kazanim_rows.append(
                            {
                                "subject": subj_name,
                                "exam_group": exam_group,
                                "grade": "Seçmeli / AYT",
                                "unit": current_unit,
                                "code": "KONU",
                                "kazanim": l,
                                "page": pno,
                            }
                        )

                # Constraint detection
                if EXCLUSION_RE.search(l) or LIMIT_RE.search(l):
                    sentences = re.split(r"(?<=[.!?])\s+", l)
                    for sent in sentences:
                        sent = sent.strip()
                        if len(sent) < 18:
                            continue
                        exc_m = [m.group(0).lower() for m in EXCLUSION_RE.finditer(sent)]
                        lim_m = [m.group(0).lower() for m in LIMIT_RE.finditer(sent)]
                        if not exc_m and not lim_m:
                            continue
                        # Avoid false positives on garbled Arapça text
                        if is_garbled_text(sent):
                            continue
                        ctype = "Kapsam Dışı / Yasak" if exc_m else "Kapsam Sınırı"
                        ckey = (subj_name, pno, sent[:80])
                        if ckey in seen_constraint_keys:
                            continue
                        seen_constraint_keys.add(ckey)
                        subj_entry["constraint_count"] += 1
                        all_constraints.append(
                            {
                                "subject": subj_name,
                                "exam_group": exam_group,
                                "grade": current_grade,
                                "unit": current_unit,
                                "page": pno,
                                "type": ctype,
                                "keywords": ", ".join(sorted(set(exc_m + lim_m))),
                                "text": sent,
                            }
                        )

        if total_checked > 0 and (garbled_pages / total_checked) > 0.35:
            subj_entry["text_extractable"] = False

        subj_entry["grades"] = seen_grades
        subj_entry["units"] = seen_units
        subjects_data.append(subj_entry)

    # Save JSONs
    with open(os.path.join(DATA_DIR, "yks_2027_ozet.json"), "w", encoding="utf-8") as f:
        json.dump(subjects_data, f, ensure_ascii=False, indent=2)

    with open(os.path.join(DATA_DIR, "yks_2027_kazanimlar.json"), "w", encoding="utf-8") as f:
        json.dump(all_kazanim_rows, f, ensure_ascii=False, indent=2)

    with open(os.path.join(DATA_DIR, "yks_2027_kisitlar.json"), "w", encoding="utf-8") as f:
        json.dump(all_constraints, f, ensure_ascii=False, indent=2)

    # Save CSVs (UTF-8 with BOM for Excel compatibility in Turkish)
    with open(os.path.join(DATA_DIR, "yks_2027_kazanimlar.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["subject", "exam_group", "grade", "unit", "code", "kazanim", "page"])
        w.writeheader()
        w.writerows(all_kazanim_rows)

    with open(os.path.join(DATA_DIR, "yks_2027_kisitlar.csv"), "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["subject", "exam_group", "grade", "unit", "page", "type", "keywords", "text"])
        w.writeheader()
        w.writerows(all_constraints)

    print(f"Total subjects: {len(subjects_data)}")
    print(f"Total kazanimlar extracted: {len(all_kazanim_rows)}")
    print(f"Total constraints extracted: {len(all_constraints)}")
    print("\nPer-subject breakdown:")
    for s in subjects_data:
        ext = "OK" if s["text_extractable"] else "GARBLED_FONT"
        print(
            f"  - {s['subject']} ({s['page_start']}-{s['page_end']}): "
            f"{len(s['units'])} units, {s['kazanim_count']} kazanim, {s['constraint_count']} constraints [{ext}]"
        )


if __name__ == "__main__":
    extract_all()
