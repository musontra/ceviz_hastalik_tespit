"""
build_docx.py
─────────────
FINAL_RAPOR içeriğini, Samsun Üniversitesi Bitirme Projesi Yazım Kılavuzu'na uygun
biçimlendirmeyle bir Word (.docx) belgesine dönüştürür.

Biçim:
  • A4, kenar boşlukları: üst 2.5 / alt 2.5 / sağ 2.5 / sol 3 cm
  • Times New Roman 12 pt, 1.5 satır aralığı, iki yana yaslı, ilk satır girintisi 1 cm
  • Paragraf önce/sonra 6 nk
  • Tablolar 10 pt, başlık satırı kalın
  • Sayfa no: ön sayfalar Romen (I, II, ...), Giriş'ten itibaren Arap (1, 2, ...)
  • Placeholder'lar (Mert Ali KELEŞ vb.) olduğu gibi bırakılır

Kullanım:
    python build_docx.py
Çıktı:
    FINAL_RAPOR.docx
"""

import os
from docx import Document
from docx.shared import Pt, Cm, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

FONT = "Times New Roman"

doc = Document()

# ─── VARSAYILAN STİL ────────────────────────────────────────────────────────
normal = doc.styles["Normal"]
normal.font.name = FONT
normal.font.size = Pt(12)
normal.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
pf = normal.paragraph_format
pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
pf.space_before = Pt(6)
pf.space_after = Pt(6)

# ─── BAŞLIK STİLLERİ (İçindekiler/TOC için Word "Heading" stillerine bağlanır) ─
# Tez biçimi: Times New Roman 12 pt, kalın, siyah. Renkli varsayılan ezilir.
for _hname, _indent in [("Heading 1", 0.0), ("Heading 2", 0.5), ("Heading 3", 1.0)]:
    _st = doc.styles[_hname]
    _st.font.name = FONT
    _st.font.size = Pt(12)
    _st.font.bold = True
    _st.font.color.rgb = RGBColor(0, 0, 0)
    _rpr = _st.element.get_or_add_rPr()
    _rf = _rpr.find(qn("w:rFonts"))
    if _rf is None:
        _rf = OxmlElement("w:rFonts"); _rpr.append(_rf)
    _rf.set(qn("w:ascii"), FONT); _rf.set(qn("w:hAnsi"), FONT); _rf.set(qn("w:eastAsia"), FONT)
    _pf = _st.paragraph_format
    _pf.left_indent = Cm(_indent)
    _pf.space_before = Pt(6)
    _pf.space_after = Pt(6)
    _pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    _pf.keep_with_next = True


# ─── YARDIMCI FONKSİYONLAR ──────────────────────────────────────────────────
def _set_run(run, size=12, bold=False, italic=False):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    rpr = run._element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.append(rfonts)
    rfonts.set(qn("w:ascii"), FONT)
    rfonts.set(qn("w:hAnsi"), FONT)
    rfonts.set(qn("w:eastAsia"), FONT)


def body(text="", justify=True, indent=True, size=12, bold=False, italic=False,
         space_before=6, space_after=6):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if justify else WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    if indent:
        pf.first_line_indent = Cm(1)
    if text:
        r = p.add_run(text)
        _set_run(r, size=size, bold=bold, italic=italic)
    return p


def body_rich(parts, justify=True, indent=True):
    """parts: [(text, bold, italic), ...] tek paragrafta karışık biçim."""
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY if justify else WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_before = Pt(6)
    pf.space_after = Pt(6)
    if indent:
        pf.first_line_indent = Cm(1)
    for text, b, i in parts:
        r = p.add_run(text)
        _set_run(r, size=12, bold=b, italic=i)
    return p


def heading_center(text, size=14, bold=True, space_before=12, space_after=12):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_before = Pt(space_before)
    pf.space_after = Pt(space_after)
    r = p.add_run(text)
    _set_run(r, size=size, bold=bold)
    return p


def heading(text, level=1):
    """Sola yaslı kalın başlık (Word Heading stili -> İçindekiler'e girer)."""
    style = {1: "Heading 1", 2: "Heading 2", 3: "Heading 3"}.get(level, "Heading 3")
    p = doc.add_paragraph(text, style=style)
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    return p


def heading1_center(text):
    """Ortalı ana başlık; Word 'Heading 1' stiliyle (İçindekiler'e girer)."""
    p = doc.add_paragraph(text, style="Heading 1")
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.left_indent = Cm(0)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after = Pt(12)
    return p


def add_toc():
    """Word otomatik İçindekiler alanı (sayfa numaralı, noktalı, 1-3 düzey)."""
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.SINGLE
    run = p.add_run()
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    f1.set(qn("w:dirty"), "true")  # Word'ü açılışta TOC'u tam yeniden oluşturmaya zorlar
    instr = OxmlElement("w:instrText"); instr.set(qn("xml:space"), "preserve")
    instr.text = 'TOC \\o "1-3" \\h \\z \\u'
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "separate")
    run._r.append(f1); run._r.append(instr); run._r.append(f2)
    ph = p.add_run("İçindekiler Word'de otomatik oluşur. Görünmüyorsa bu alana sağ tıklayıp "
                   "“Alanı Güncelle” (F9) deyin.")
    _set_run(ph, size=12, italic=True)
    end_run = p.add_run()
    f3 = OxmlElement("w:fldChar"); f3.set(qn("w:fldCharType"), "end")
    end_run._r.append(f3)


def bullet(text):
    p = doc.add_paragraph(style="List Bullet")
    pf = p.paragraph_format
    pf.line_spacing_rule = WD_LINE_SPACING.ONE_POINT_FIVE
    pf.space_before = Pt(3)
    pf.space_after = Pt(3)
    # metni biçimli ekle (kalın kısımlar ** ile)
    import re
    parts = re.split(r"(\*\*.*?\*\*)", text)
    for part in parts:
        if part.startswith("**") and part.endswith("**"):
            r = p.add_run(part[2:-2]); _set_run(r, size=12, bold=True)
        elif part:
            r = p.add_run(part); _set_run(r, size=12)
    return p


def make_table(headers, rows, caption=None):
    if caption:
        cp = doc.add_paragraph()
        cp.alignment = WD_ALIGN_PARAGRAPH.LEFT
        cp.paragraph_format.space_before = Pt(6)
        cp.paragraph_format.space_after = Pt(6)
        cp.paragraph_format.line_spacing = 1.0
        # "Tablo X." kalın, başlık normal
        import re
        m = re.match(r"(Tablo \d+\.)\s*(.*)", caption)
        if m:
            r1 = cp.add_run(m.group(1) + " "); _set_run(r1, size=10, bold=True)
            r2 = cp.add_run(m.group(2)); _set_run(r2, size=10, bold=False)
        else:
            r = cp.add_run(caption); _set_run(r, size=10, bold=True)

    table = doc.add_table(rows=1, cols=len(headers))
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = table.rows[0].cells
    for i, h in enumerate(headers):
        hdr[i].text = ""
        para = hdr[i].paragraphs[0]
        para.alignment = WD_ALIGN_PARAGRAPH.CENTER
        para.paragraph_format.line_spacing = 1.0
        para.paragraph_format.space_before = Pt(2)
        para.paragraph_format.space_after = Pt(2)
        r = para.add_run(h); _set_run(r, size=10, bold=True)
    for row in rows:
        cells = table.add_row().cells
        for i, val in enumerate(row):
            cells[i].text = ""
            para = cells[i].paragraphs[0]
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER if i > 0 else WD_ALIGN_PARAGRAPH.LEFT
            para.paragraph_format.line_spacing = 1.0
            para.paragraph_format.space_before = Pt(2)
            para.paragraph_format.space_after = Pt(2)
            bold = val.strip().startswith("**") and val.strip().endswith("**")
            txt = val.strip().strip("*")
            r = para.add_run(txt); _set_run(r, size=10, bold=bold)
    body("", indent=False, space_before=0, space_after=6)
    return table


def add_figure(path, caption, width_cm=15.0):
    import re
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(6)
    p.paragraph_format.space_after = Pt(2)
    run = p.add_run()
    run.add_picture(path, width=Cm(width_cm))
    # Başlık: şeklin ALTINDA, "Şekil X." kalın, 10 pt, ortalı
    cp = doc.add_paragraph()
    cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    cp.paragraph_format.line_spacing = 1.0
    cp.paragraph_format.space_before = Pt(2)
    cp.paragraph_format.space_after = Pt(12)
    m = re.match(r"(Şekil \d+\.)\s*(.*)", caption)
    if m:
        r1 = cp.add_run(m.group(1) + " "); _set_run(r1, size=10, bold=True)
        r2 = cp.add_run(m.group(2)); _set_run(r2, size=10, bold=False)
    else:
        r = cp.add_run(caption); _set_run(r, size=10, bold=True)


def add_app_screenshots(paths, caption, width_cm=15.0):
    """Verilen telefon ekran görüntülerini yan yana birleştirip Şekil olarak ekler.
    Dosyalar yoksa yer tutucu bir not yazar."""
    existing = [p for p in paths if os.path.exists(p)]
    if len(existing) == len(paths) and existing:
        from PIL import Image
        H = 1100  # ortak yükseklik (px)
        resized = []
        for p in existing:
            im = Image.open(p).convert("RGB")
            w = int(im.width * H / im.height)
            resized.append(im.resize((w, H)))
        gap = 35
        total_w = sum(im.width for im in resized) + gap * (len(resized) - 1)
        montage = Image.new("RGB", (total_w, H), "white")
        x = 0
        for im in resized:
            montage.paste(im, (x, 0))
            x += im.width + gap
        out = "figures/sekil5_uygulama.png"
        montage.save(out)
        add_figure(out, caption, width_cm=width_cm)
    else:
        pp = body("[Şekil 5 yer tutucu] Mobil uygulama ekran görüntüleri henüz eklenmedi. "
                  "Lütfen 3 ekran görüntüsünü figures/ klasörüne uygulama1.png, uygulama2.png, "
                  "uygulama3.png olarak kaydedip build_docx.py'yi yeniden çalıştırın.",
                  indent=False)
        pp.runs[0].italic = True


def add_page_number_footer(section, fmt="decimal", start=1):
    """Bölüm sayfa no biçimini ayarlar ve ortalı PAGE alanı ekler."""
    sectPr = section._sectPr
    pgNumType = sectPr.find(qn("w:pgNumType"))
    if pgNumType is None:
        pgNumType = OxmlElement("w:pgNumType")
        sectPr.append(pgNumType)
    pgNumType.set(qn("w:fmt"), fmt)          # 'upperRoman' | 'decimal'
    pgNumType.set(qn("w:start"), str(start))

    footer = section.footer
    footer.is_linked_to_previous = False
    p = footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    # mevcut içerikleri temizle
    for r in list(p.runs):
        r._element.getparent().remove(r._element)
    run = p.add_run()
    _set_run(run, size=12)
    f1 = OxmlElement("w:fldChar"); f1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = "PAGE"
    f2 = OxmlElement("w:fldChar"); f2.set(qn("w:fldCharType"), "end")
    run._r.append(f1); run._r.append(it); run._r.append(f2)


def clear_footer(section):
    section.footer.is_linked_to_previous = False
    p = section.footer.paragraphs[0]
    for r in list(p.runs):
        r._element.getparent().remove(r._element)


def page_break():
    doc.add_page_break()


# ─── KENAR BOŞLUKLARI (tüm bölümler) ────────────────────────────────────────
def set_margins(section):
    section.top_margin = Cm(2.5)
    section.bottom_margin = Cm(2.5)
    section.right_margin = Cm(2.5)
    section.left_margin = Cm(3.0)


sec0 = doc.sections[0]
set_margins(sec0)

# ═══════════════════════════════════════════════════════════════════════════
# BÖLÜM 0 — DIŞ KAPAK (sayfa numarasız)
# ═══════════════════════════════════════════════════════════════════════════
clear_footer(sec0)
for _ in range(2):
    body("", indent=False, space_before=0, space_after=0)
heading_center("SAMSUN ÜNİVERSİTESİ", size=16)
heading_center("MÜHENDİSLİK FAKÜLTESİ", size=16)
for _ in range(3):
    body("", indent=False, space_before=0, space_after=0)
heading_center("DERİN ÖĞRENME İLE İKİ AŞAMALI", size=16)
heading_center("CEVİZ YAPRAĞI HASTALIĞI TESPİTİ", size=16)
for _ in range(3):
    body("", indent=False, space_before=0, space_after=0)
heading_center("Mert Ali KELEŞ", size=14, bold=False)
for _ in range(3):
    body("", indent=False, space_before=0, space_after=0)
heading_center("BİTİRME PROJESİ", size=14)
heading_center("Yazılım Mühendisliği Bölümü", size=12, bold=False)
heading_center("Danışman: Dr. Öğr. Üyesi Alper Talha KARADENİZ", size=12, bold=False)
for _ in range(4):
    body("", indent=False, space_before=0, space_after=0)
heading_center("Haziran 2026", size=12, bold=False)
heading_center("SAMSUN", size=12, bold=False)

# ═══════════════════════════════════════════════════════════════════════════
# BÖLÜM 1 — ÖN SAYFALAR (Romen rakamı)
# ═══════════════════════════════════════════════════════════════════════════
sec1 = doc.add_section(WD_SECTION.NEW_PAGE)
set_margins(sec1)
add_page_number_footer(sec1, fmt="upperRoman", start=1)

# İÇ KAPAK
for _ in range(2):
    body("", indent=False, space_before=0, space_after=0)
heading_center("SAMSUN ÜNİVERSİTESİ", size=14)
heading_center("MÜHENDİSLİK FAKÜLTESİ", size=14)
for _ in range(2):
    body("", indent=False, space_before=0, space_after=0)
heading_center("DERİN ÖĞRENME İLE İKİ AŞAMALI", size=14)
heading_center("CEVİZ YAPRAĞI HASTALIĞI TESPİTİ", size=14)
for _ in range(2):
    body("", indent=False, space_before=0, space_after=0)
heading_center("Mert Ali KELEŞ", size=12, bold=False)
for _ in range(2):
    body("", indent=False, space_before=0, space_after=0)
heading_center("BİTİRME PROJESİ", size=12)
heading_center("Yazılım Mühendisliği Bölümü", size=12, bold=False)
heading_center("Danışman: Dr. Öğr. Üyesi Alper Talha KARADENİZ", size=12, bold=False)
for _ in range(3):
    body("", indent=False, space_before=0, space_after=0)
heading_center("Haziran 2026", size=12, bold=False)

# ONAY SAYFASI
page_break()
heading_center("BİTİRME PROJESİ ONAYI", size=12)
body("Mert Ali KELEŞ'in “Derin Öğrenme ile İki Aşamalı Ceviz Yaprağı "
     "Hastalığı Tespiti” başlıklı bitirme projesi …/…/20… tarihinde aşağıdaki "
     "jüri tarafından değerlendirilerek Samsun Üniversitesi Mühendislik Fakültesi "
     "Eğitim-Öğretim ve Sınav Yönetmeliği’nin ilgili maddeleri uyarınca, Yazılım "
     "Mühendisliği Bölümünde Bitirme Projesi olarak kabul edilmiştir.", indent=False)
body("", indent=False)
make_table(
    ["Jüri Üyeleri", "Unvanı Adı Soyadı", "İmza"],
    [["Üye (Danışman)", "Dr. Öğr. Üyesi Alper Talha KARADENİZ", "…………"],
     ["Üye", "……………………………", "…………"],
     ["Üye", "……………………………", "…………"]],
)
body("", indent=False)
heading_center("Doç. Dr. Muammer TÜRKOĞLU", size=12, bold=False)
heading_center("Bölüm Başkanı", size=12, bold=False)

# BİLDİRİM SAYFASI
page_break()
heading_center("ETİK İLKE VE KURALLARA UYGUNLUK BEYANNAMESİ", size=12)
body("Bu bitirme projesinin bana ait, özgün bir çalışma olduğunu; çalışmamın hazırlık, "
     "veri toplama, analiz ve bilgilerin sunumu olmak üzere tüm aşamalarında bilimsel "
     "etik ilke ve kurallara uygun davrandığımı; bu çalışma kapsamında elde edilen tüm "
     "veri ve bilgiler için kaynak gösterdiğimi ve bu kaynaklara kaynakçada yer "
     "verdiğimi; bu çalışmanın Samsun Üniversitesi tarafından kullanılan “bilimsel "
     "intihal tespit programı” ile tarandığını ve hiçbir şekilde “intihal içermediğini” "
     "beyan ederim. Herhangi bir zamanda, çalışmamla ilgili yaptığım bu beyana aykırı "
     "bir durumun saptanması durumunda, ortaya çıkacak tüm ahlaki ve hukuki sonuçları "
     "kabul ettiğimi bildiririm.")
for _ in range(3):
    body("", indent=False)
p = body("Mert Ali KELEŞ", indent=False, justify=False)
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p = body("(İmza)", indent=False, justify=False)
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT

# ÖNSÖZ
page_break()
heading_center("ÖNSÖZ", size=12)
body("Tarımsal üretimde verim kaybının en önemli nedenlerinden biri bitki hastalıklarının "
     "geç teşhis edilmesidir. Ceviz yetiştiriciliğinde de yaprak hastalıkları, erken tanı "
     "konulamadığında ürün kalitesini ve miktarını olumsuz etkilemektedir. Bu çalışmada, "
     "ceviz yaprağı görüntülerinden hastalık tespiti yapan, derin öğrenme tabanlı ve mobil "
     "cihazlardan erişilebilen iki aşamalı bir sistem geliştirilmiştir.")
body("Çalışmanın her aşamasında değerli yönlendirmeleriyle katkı sağlayan danışmanım "
     "Dr. Öğr. Üyesi Alper Talha KARADENİZ'e teşekkürlerimi sunarım. Ayrıca eğitim hayatım boyunca "
     "desteklerini esirgemeyen aileme şükranlarımı bildiririm.")
for _ in range(2):
    body("", indent=False)
p = body("Mert Ali KELEŞ", indent=False, justify=False)
p.alignment = WD_ALIGN_PARAGRAPH.RIGHT
p = body("Haziran 2026", indent=False, justify=False)
p.alignment = WD_ALIGN_PARAGRAPH.LEFT

# İÇİNDEKİLER (Word otomatik alanı — gerçek sayfa numaralı, hiyerarşik)
page_break()
heading_center("İÇİNDEKİLER", size=12)
add_toc()

# ÖZET
page_break()
heading1_center("ÖZET")
heading_center("DERİN ÖĞRENME İLE İKİ AŞAMALI CEVİZ YAPRAĞI HASTALIĞI TESPİTİ",
               size=12)
heading_center("Mert Ali KELEŞ", size=12, bold=False, space_before=6, space_after=2)
heading_center("Yazılım Mühendisliği Bölümü", size=12, bold=False, space_before=2, space_after=2)
heading_center("Samsun Üniversitesi, Mühendislik Fakültesi, Haziran 2026",
               size=12, bold=False, space_before=2, space_after=2)
heading_center("Danışman: Dr. Öğr. Üyesi Alper Talha KARADENİZ",
               size=12, bold=False, space_before=2, space_after=10)
body_rich([
    ("Bu bitirme projesinde, ceviz (", False, False),
    ("Juglans regia", False, True),
    (" L.) yapraklarında görülen hastalıkların görüntü üzerinden otomatik olarak tespit "
     "edilmesini sağlayan, derin öğrenme tabanlı iki aşamalı bir sistem geliştirilmiştir. "
     "Çalışmada, dört hastalık (antraknoz, yaprak leke, parmakçık akarı, kurşun deliği) ve "
     "bir sağlıklı sınıf olmak üzere toplam beş sınıfa ait 5.030 görüntüden oluşan bir veri "
     "kümesi kullanılmıştır. Hastalık sınıflandırması için MobileNetV2, ResNet50 ve "
     "EfficientNet-B0 evrişimli sinir ağı modelleri transfer öğrenme yöntemiyle eğitilmiş ve "
     "karşılaştırılmıştır. EfficientNet-B0 modeli %99,31 test doğruluğu ile en başarılı "
     "model olarak belirlenmiştir. Tek aşamalı sınıflandırıcının, ceviz yaprağı içermeyen "
     "(özellikle koyu kahverengi ve siyah tonlu) görüntüleri dahi yüksek güvenle bir "
     "hastalık sınıfına atadığı tespit edilmiştir. Bu sorunun, kapalı küme (closed-set) "
     "sınıflandırmanın doğasından kaynaklandığı belirlenmiştir. Sorunun giderilmesi "
     "amacıyla, hastalık modelinin önüne, görüntünün ceviz yaprağı olup olmadığına karar "
     "veren ikili bir “gate” modeli eklenmiştir. Bu model, 4.022 ceviz yaprağı ve 4.100 "
     "ceviz dışı görüntü ile eğitilmiş ve %99,92 test doğruluğuna ulaşmıştır. Geliştirilen "
     "iki aşamalı sistem, FastAPI tabanlı bir uygulama programlama arayüzü (API) ve Flutter "
     "ile geliştirilen bir mobil uygulama üzerinden son kullanıcıya sunulmuştur. Sonuç "
     "olarak, önerilen yaklaşım sayesinde sistemin ceviz dışı görüntüleri güvenle reddettiği "
     "ve yanlış pozitif tahminlerin önemli ölçüde azaltıldığı gözlemlenmiştir.", False, False),
])
body_rich([("Anahtar Sözcükler: ", True, False),
           ("Derin Öğrenme, Evrişimli Sinir Ağları, Bitki Hastalığı Tespiti, "
            "Transfer Öğrenme, EfficientNet.", False, False)], indent=False)

# ABSTRACT
page_break()
heading1_center("ABSTRACT")
heading_center("TWO-STAGE WALNUT LEAF DISEASE DETECTION USING DEEP LEARNING",
               size=12)
heading_center("Mert Ali KELEŞ", size=12, bold=False, space_before=6, space_after=2)
heading_center("Department of Software Engineering", size=12, bold=False, space_before=2, space_after=2)
heading_center("Samsun University, Faculty of Engineering, June 2026",
               size=12, bold=False, space_before=2, space_after=2)
heading_center("Supervisor: Dr. Öğr. Üyesi Alper Talha KARADENİZ",
               size=12, bold=False, space_before=2, space_after=10)
body_rich([
    ("In this graduation project, a deep learning based two-stage system has been developed "
     "to automatically detect diseases observed on walnut (", False, False),
    ("Juglans regia", False, True),
    (" L.) leaves from images. A dataset consisting of 5,030 images belonging to five "
     "classes, namely four diseases (anthracnose, leaf blotch, gall mite, shot hole) and "
     "one healthy class, was used in the study. For disease classification, MobileNetV2, "
     "ResNet50 and EfficientNet-B0 convolutional neural network models were trained and "
     "compared using transfer learning. The EfficientNet-B0 model was determined to be the "
     "most successful model with a test accuracy of 99.31%. It was observed that the single-stage classifier "
     "assigned even images that did not contain walnut leaves (especially those with dark "
     "brown and black tones) to a disease class with high confidence. This problem was found "
     "to originate from the nature of closed-set classification. In order to overcome this "
     "problem, a binary “gate” model that decides whether the image is a walnut leaf was "
     "added before the disease model. This model was trained with 4,022 walnut leaf images "
     "and 4,100 non-walnut images, reaching a test accuracy of 99.92%. The developed "
     "two-stage system was presented to the end user through a FastAPI based application "
     "programming interface (API) and a mobile application developed with Flutter. As a "
     "result, it was observed that the system reliably rejected non-walnut images and false "
     "positive predictions were significantly reduced.", False, False),
])
body_rich([("Keywords: ", True, False),
           ("Deep Learning, Convolutional Neural Networks, Plant Disease Detection, "
            "Transfer Learning, EfficientNet.", False, False)], indent=False)

# TABLOLAR LİSTESİ
page_break()
heading1_center("TABLOLAR LİSTESİ")
for t in [
    "Tablo 1. Veri kümesinin sınıflara göre dağılımı",
    "Tablo 2. Hastalık sınıflandırma modellerinin karşılaştırılması",
    "Tablo 3. Gate modeli eğitim ve değerlendirme ayarları",
    "Tablo 4. Gate modelinin başarım sonuçları",
    "Tablo 5. İki aşamalı sistemin uçtan uca doğrulama sonuçları",
]:
    body(t, indent=False, justify=False, space_before=3, space_after=3)

# ŞEKİLLER LİSTESİ
page_break()
heading1_center("ŞEKİLLER LİSTESİ")
for s in [
    "Şekil 1. Genel sistem mimarisi",
    "Şekil 2. İki aşamalı sınıflandırma akış şeması",
    "Şekil 3. EfficientNet-B0 hastalık modeli eğitim grafikleri",
    "Şekil 4. Gate modeli eğitim grafikleri",
    "Şekil 5. Mobil uygulama ekran görüntüleri",
]:
    body(s, indent=False, justify=False, space_before=3, space_after=3)

# KISALTMALAR LİSTESİ
page_break()
heading1_center("KISALTMALAR LİSTESİ")
make_table(
    ["Kısaltma", "Açıklama"],
    [["API", "Application Programming Interface (Uygulama Programlama Arayüzü)"],
     ["CNN", "Convolutional Neural Network (Evrişimli Sinir Ağı)"],
     ["CPU", "Central Processing Unit (Merkezi İşlem Birimi)"],
     ["GPU", "Graphics Processing Unit (Grafik İşlem Birimi)"],
     ["HTTP", "Hypertext Transfer Protocol"],
     ["JSON", "JavaScript Object Notation"],
     ["OOD", "Out-of-Distribution (Dağılım Dışı)"],
     ["ReLU", "Rectified Linear Unit"],
     ["RGB", "Red-Green-Blue (Kırmızı-Yeşil-Mavi)"]],
)

# ═══════════════════════════════════════════════════════════════════════════
# BÖLÜM 2 — METİN (Arap rakamı, 1'den başlar)
# ═══════════════════════════════════════════════════════════════════════════
sec2 = doc.add_section(WD_SECTION.NEW_PAGE)
set_margins(sec2)
add_page_number_footer(sec2, fmt="decimal", start=1)

# GİRİŞ
heading1_center("GİRİŞ")
body("Tarım, dünya nüfusunun gıda ihtiyacının karşılanmasında temel sektörlerden biridir ve "
     "bitkisel üretimde yaşanan kayıpların önemli bir bölümü hastalıklardan kaynaklanmaktadır. "
     "Ceviz, ekonomik değeri yüksek bir sert kabuklu meyve türü olup, yetiştiriciliği sırasında "
     "antraknoz, yaprak leke hastalığı, kurşun deliği hastalığı ve parmakçık akarı gibi çeşitli "
     "yaprak hastalıklarına maruz kalmaktadır. Bu hastalıkların erken dönemde teşhis edilmesi, "
     "uygun mücadele yöntemlerinin zamanında uygulanabilmesi ve verim kaybının önlenmesi "
     "açısından kritik öneme sahiptir. Geleneksel teşhis yöntemleri uzman bilgisi gerektirmekte, "
     "zaman almakta ve her üreticinin kolayca erişebileceği bir imkân sunmamaktadır.")
body("Son yıllarda derin öğrenme yöntemleri, görüntü sınıflandırma problemlerinde insan "
     "performansına yaklaşan sonuçlar üretmiştir (LeCun, Bengio ve Hinton, 2015). Özellikle "
     "evrişimli sinir ağları (CNN), bitki hastalıklarının yaprak görüntülerinden otomatik olarak "
     "tespit edilmesinde başarıyla kullanılmıştır (Mohanty, Hughes ve Salathé, 2016; Ferentinos, "
     "2018). Bu yöntemlerin mobil cihazlarla birleştirilmesi, sahadaki üreticinin uzmana ihtiyaç "
     "duymadan hızlı bir ön tanı elde etmesini mümkün kılmaktadır.")
body("Bu çalışmada, ceviz yaprağı görüntülerinden hastalık tespiti yapan bir derin öğrenme "
     "sistemi geliştirilmiştir. Çalışmanın başlangıcında tek bir evrişimli sinir ağı modeli ile "
     "beş sınıflı (dört hastalık ve bir sağlıklı) bir sınıflandırıcı eğitilmiştir. Ancak yapılan "
     "denemelerde, sisteme ceviz yaprağı içermeyen bir görüntü verildiğinde dahi modelin bu "
     "görüntüyü yüksek güvenle bir hastalık sınıfına atadığı gözlemlenmiştir. Bu durumun, ceviz "
     "hastalıklarının baskın renklerinin kahverengi ve siyah tonlarında olması nedeniyle, benzer "
     "renk dağılımına sahip ilgisiz görüntülerde belirginleştiği belirlenmiştir. Söz konusu sorun, "
     "bir sınıflandırıcının yalnızca eğitildiği sınıflar arasında karar verebildiği, eğitim "
     "sırasında görülmeyen bir girdiyi reddedemediği “kapalı küme sınıflandırma” probleminin "
     "tipik bir sonucudur (Hendrycks ve Gimpel, 2017).")
body("Bu sorunun giderilmesi amacıyla, çalışmada iki aşamalı bir yaklaşım önerilmiştir. Birinci "
     "aşamada, görüntünün ceviz yaprağı olup olmadığına karar veren ikili bir “gate” (kapı) "
     "modeli kullanılmaktadır. Yalnızca ceviz yaprağı olarak sınıflandırılan görüntüler, ikinci "
     "aşamada hastalık sınıflandırıcısına iletilmektedir. Aksi durumda görüntü reddedilmekte ve "
     "kullanıcı uyarılmaktadır. Geliştirilen sistem, bir API ve mobil uygulama aracılığıyla son "
     "kullanıcıya sunulmuştur.")
body("Çalışmanın amacı; (i) ceviz yaprağı hastalıklarını yüksek doğrulukla sınıflandırabilen bir "
     "derin öğrenme modeli geliştirmek, (ii) ilgisiz/ceviz dışı görüntülerin yol açtığı yanlış "
     "pozitif tahminleri ikili bir doğrulama modeliyle ortadan kaldırmak ve (iii) bu yetenekleri "
     "kullanıcı dostu bir mobil uygulama üzerinden erişilebilir kılmaktır.")
body("Çalışma boyunca izlenen yöntem ve elde edilen bulgular üç ana bölümde sunulmuştur. Birinci "
     "bölümde ceviz hastalıkları ve derin öğrenmeye ilişkin kuramsal çerçeve ile ilgili "
     "çalışmalar; ikinci bölümde kullanılan veri kümesi, model mimarileri ve sistem tasarımı; "
     "üçüncü bölümde ise deneysel bulgular ve değerlendirmeler ele alınmıştır. Sonuç ve öneriler "
     "bölümünde ise elde edilen çıktılar özetlenmiş ve gelecekte yapılabilecek çalışmalara yönelik "
     "öneriler sunulmuştur.")

# BİRİNCİ BÖLÜM
page_break()
heading_center("BİRİNCİ BÖLÜM", size=13)
heading1_center("GENEL BİLGİLER VE İLGİLİ ÇALIŞMALAR")
heading("1. Ceviz Yaprağı Hastalıkları", 1)
body("Cevizde verim ve kaliteyi düşüren başlıca yaprak hastalıkları fungal ve akar kaynaklı "
     "etmenlerden oluşmaktadır. Bu çalışmada ele alınan dört hastalık ve sağlıklı yaprak durumu "
     "aşağıda kısaca tanıtılmıştır.")
body_rich([("Antraknoz: ", True, False),
           ("Genellikle fungal bir etmenin neden olduğu, yapraklarda kahverengi-siyah düzensiz "
            "lekeler ve erken yaprak dökülmesi ile karakterize edilen bir hastalıktır. Nemli ve "
            "yağışlı dönemlerde hızla yayılmaktadır.", False, False)])
body_rich([("Yaprak Leke Hastalığı (Blotch): ", True, False),
           ("Yapraklarda büyük, düzensiz kahverengi lekeler ve leke kenarlarında sararma ile "
            "kendini gösterir. Şiddetli enfeksiyonlarda yaprak dökülmesine yol açar.", False, False)])
body_rich([("Parmakçık Akarı (Gall Mite): ", True, False),
           ("Akar kaynaklı bir zararlı olup, yaprak yüzeyinde kabarık galler (ur) ve şekil "
            "bozuklukları oluşturur.", False, False)])
body_rich([("Kurşun Deliği Hastalığı (Shot Hole): ", True, False),
           ("Yapraklarda küçük kahverengi lekelerin ortasının dökülmesiyle oluşan delikli bir "
            "görünümle karakterizedir.", False, False)])
body_rich([("Sağlıklı Yaprak (Normal): ", True, False),
           ("Herhangi bir hastalık belirtisi taşımayan, doğal yeşil renk ve dokuya sahip "
            "yaprakları ifade eder.", False, False)])
body("Bu hastalıkların belirtilerinin büyük bölümünün kahverengi ve siyah renk tonlarında "
     "yoğunlaştığı dikkat çekmektedir. Bu durum, sınıflandırma modelinin renk dağılımına aşırı "
     "duyarlı hâle gelmesine ve benzer renkteki ilgisiz görüntüleri yanlışlıkla hastalıklı olarak "
     "değerlendirmesine zemin hazırlamaktadır. Bu gözlem, çalışmanın temel motivasyonlarından "
     "biridir.")

heading("1.1. Derin Öğrenme ve Evrişimli Sinir Ağları", 2)
body("Derin öğrenme, çok katmanlı yapay sinir ağları aracılığıyla verinin ham hâlinden "
     "hiyerarşik öznitelikler öğrenen bir makine öğrenmesi yaklaşımıdır (LeCun vd., 2015). "
     "Görüntü işleme alanında en yaygın kullanılan derin öğrenme mimarisi evrişimli sinir "
     "ağlarıdır. Evrişimli sinir ağları; evrişim (convolution) katmanları aracılığıyla kenar, "
     "doku ve şekil gibi düşük seviyeli özniteliklerden başlayarak, derin katmanlarda nesneye "
     "özgü yüksek seviyeli özniteliklere kadar uzanan bir temsil hiyerarşisi öğrenir (Krizhevsky, "
     "Sutskever ve Hinton, 2012).")
body("ImageNet gibi milyonlarca görüntü içeren büyük ölçekli veri kümelerinin ortaya çıkması "
     "(Deng vd., 2009; Russakovsky vd., 2015), derin mimarilerin eğitilebilmesini mümkün kılmış "
     "ve VGG (Simonyan ve Zisserman, 2015), ResNet (He, Zhang, Ren ve Sun, 2016) ve EfficientNet "
     "(Tan ve Le, 2019) gibi başarılı mimarilerin geliştirilmesine öncülük etmiştir.")
body_rich([("ResNet: ", True, False),
           ("He vd. (2016) tarafından önerilen artık (residual) bağlantılar, çok derin ağların "
            "eğitiminde karşılaşılan gradyan kaybolması sorununu azaltmış ve derinliğin "
            "artırılmasını mümkün kılmıştır. Bu çalışmada karşılaştırma amacıyla ResNet50 "
            "mimarisi kullanılmıştır.", False, False)])
body_rich([("EfficientNet: ", True, False),
           ("Tan ve Le (2019), ağ derinliği, genişliği ve giriş çözünürlüğünü dengeli biçimde "
            "ölçeklendiren bir bileşik ölçekleme (compound scaling) yöntemi önermiştir. Bu sayede "
            "EfficientNet modelleri, daha az parametreyle daha yüksek doğruluk elde etmektedir. "
            "Çalışmada, hesaplama maliyeti düşük olan EfficientNet-B0 mimarisi tercih edilmiştir.",
            False, False)])
body_rich([("MobileNetV2: ", True, False),
           ("Sandler vd. (2018) tarafından önerilen, ters artık (inverted residual) bloklar ve "
            "doğrusal darboğaz (linear bottleneck) yapısı kullanan hafif bir mimaridir. Düşük "
            "parametre sayısı ve hesaplama maliyeti sayesinde özellikle mobil cihazlar için "
            "tasarlanmıştır. Bu çalışmada karşılaştırma amacıyla kullanılmıştır.", False, False)])

heading("1.2. Transfer Öğrenme", 2)
body("Transfer öğrenme, büyük bir veri kümesi üzerinde önceden eğitilmiş bir modelin öğrendiği "
     "bilginin, daha küçük ve farklı bir probleme aktarılması esasına dayanır (Pan ve Yang, "
     "2010). Bu yaklaşımda, ImageNet üzerinde eğitilmiş bir ağın evrişim katmanları (öznitelik "
     "çıkarıcı) korunmakta, yalnızca sona eklenen sınıflandırıcı katman hedef probleme göre "
     "yeniden eğitilmektedir. Transfer öğrenme, sınırlı veriyle dahi yüksek doğruluk elde "
     "edilmesini sağladığından, bitki hastalığı tespiti gibi etiketli verinin görece az olduğu "
     "alanlarda sıklıkla kullanılmaktadır (Mohanty vd., 2016).")

heading("1.3. Kapalı Küme Sınıflandırma ve Dağılım Dışı Tespit", 2)
body("Standart sınıflandırma modelleri, çıkış katmanında Softmax fonksiyonu kullanır ve toplamı "
     "bire eşit olasılıklar üretir. Bu yapı gereği model, kendisine verilen her girdiyi, "
     "eğitildiği sınıflar arasından birine atamak zorundadır; “bu sınıfların hiçbiri değil” "
     "şeklinde bir karar üretemez. Bu durum “kapalı küme” varsayımı olarak adlandırılır. "
     "Hendrycks ve Gimpel (2017), Softmax tabanlı güven değerlerinin, dağılım dışı "
     "(out-of-distribution) örnekler için dahi yüksek olabildiğini ve bu nedenle tek başına güven "
     "eşiğinin güvenilir bir reddetme mekanizması sağlamadığını göstermiştir. Bu çalışmada "
     "karşılaşılan, ceviz dışı görüntülerin yüksek güvenle hastalıklı olarak sınıflandırılması "
     "sorunu, doğrudan bu olgunun bir sonucudur. Önerilen iki aşamalı yaklaşım, ayrı bir ikili "
     "doğrulama modeli aracılığıyla bu soruna pratik bir çözüm sunmaktadır.")

heading("1.4. İlgili Çalışmalar", 2)
body("Mohanty vd. (2016), 14 mahsul türü ve 26 hastalığı içeren PlantVillage veri kümesi üzerinde "
     "derin öğrenme ile %99'un üzerinde doğruluk elde etmiştir. Ferentinos (2018), 58 "
     "bitki-hastalık sınıfını kapsayan geniş bir veri kümesinde çeşitli evrişimli mimarileri "
     "değerlendirmiş ve yüksek başarım rapor etmiştir. Bu çalışmalar, kontrollü koşullarda elde "
     "edilen yüksek doğruluğu ortaya koymakla birlikte, sıklıkla yalnızca yaprak görüntüleri "
     "içeren kapalı küme senaryolarına odaklanmıştır. Gerçek dünya kullanımında karşılaşılan "
     "ilgisiz/ceviz dışı görüntülerin reddedilmesi konusu, görece daha az ele alınmıştır. Bu "
     "bitirme projesi, bu boşluğa yönelik olarak, alan özelinde (ceviz) bir doğrulama aşaması "
     "önermesiyle ilgili çalışmalardan ayrışmaktadır.")

# İKİNCİ BÖLÜM
page_break()
heading_center("İKİNCİ BÖLÜM", size=13)
heading1_center("MATERYAL VE YÖNTEM")
heading("2. Veri Kümesi", 1)
body("Çalışmada kullanılan veri kümesi, dört hastalık ve bir sağlıklı sınıf olmak üzere beş "
     "sınıfa ait ceviz yaprağı görüntülerinden oluşmaktadır. Veri kümesi, modelin eğitimi ve "
     "değerlendirilmesi amacıyla eğitim ve test olmak üzere iki alt kümeye ayrılmıştır. Sınıflara "
     "göre görüntü dağılımı Tablo 1'de verilmiştir.")
make_table(
    ["Sınıf", "Eğitim", "Test", "Toplam"],
    [["Antraknoz (Anthracnose)", "648", "162", "810"],
     ["Yaprak Leke (Blotch)", "1.354", "339", "1.693"],
     ["Parmakçık Akarı (Gall Mite)", "392", "98", "490"],
     ["Sağlıklı (Normal)", "712", "178", "890"],
     ["Kurşun Deliği (Shot Hole)", "916", "231", "1.147"],
     ["**Toplam**", "**4.022**", "**1.008**", "**5.030**"]],
    caption="Tablo 1. Veri kümesinin sınıflara göre dağılımı",
)
body("Tablo 1'de görüldüğü üzere veri kümesi sınıflar arasında dengesizlik göstermektedir; en "
     "kalabalık sınıf (Blotch) ile en az örneğe sahip sınıf (Gall Mite) arasında yaklaşık 3,5 kat "
     "fark bulunmaktadır. Bu dengesizliğin etkisini azaltmak amacıyla eğitim aşamasında veri "
     "çoğaltma (data augmentation) teknikleri uygulanmıştır.")

heading("2.1. Görüntü Ön İşleme ve Veri Çoğaltma", 2)
body("Tüm görüntüler, kullanılan evrişimli mimarilerin giriş gereksinimine uygun olarak 224 × 224 "
     "piksel boyutuna ölçeklenmiştir. Ardından görüntüler tensöre dönüştürülmüş ve ImageNet veri "
     "kümesinin kanal bazlı ortalama ([0,485, 0,456, 0,406]) ve standart sapma ([0,229, 0,224, "
     "0,225]) değerleriyle normalize edilmiştir. Bu normalizasyon, transfer öğrenmede önceden "
     "eğitilmiş ağırlıkların tutarlı çalışabilmesi için gereklidir.")
body("Eğitim kümesine, modelin ezberlemesini (overfitting) önlemek ve genelleme yeteneğini "
     "artırmak amacıyla aşağıdaki veri çoğaltma işlemleri uygulanmıştır: rastgele yatay çevirme, "
     "rastgele dikey çevirme, ±20 derece rastgele döndürme ve parlaklık/kontrast/doygunluk "
     "değerlerinde rastgele değişim (color jitter). Doğrulama ve test kümelerine ise yalnızca "
     "yeniden boyutlandırma ve normalizasyon uygulanmıştır.")

heading("2.2. Hastalık Sınıflandırma Modeli", 2)
body("Hastalık sınıflandırması için MobileNetV2, ResNet50 ve EfficientNet-B0 mimarileri transfer "
     "öğrenme yöntemiyle eğitilmiş ve karşılaştırılmıştır. Üç modelde de ImageNet üzerinde önceden "
     "eğitilmiş ağırlıklar kullanılmış ve öznitelik çıkarıcı katmanların ağırlıkları "
     "dondurulmuştur (requires_grad = False). Modellerin yalnızca sona eklenen sınıflandırıcı "
     "katmanları eğitilmiştir. "
     "EfficientNet-B0 için sınıflandırıcı katman; bir bırakma (dropout, 0,3) katmanı, 256 nöronlu "
     "tam bağlı katman, ReLU etkinleştirme fonksiyonu, ikinci bir bırakma (0,2) katmanı ve beş "
     "çıkışlı (sınıf sayısı kadar) son katmandan oluşturulmuştur.")
body("Modeller, çapraz entropi (cross-entropy) yitim fonksiyonu ve Adam optimizasyon algoritması "
     "(Kingma ve Ba, 2015) ile 0,001 öğrenme oranı kullanılarak 25 dönem (epoch) boyunca "
     "eğitilmiştir. Doğrulama doğruluğu iyileşmediğinde öğrenme oranını yarıya indiren bir öğrenme "
     "oranı zamanlayıcısı (ReduceLROnPlateau) kullanılmıştır. Her dönemde en yüksek doğrulama "
     "doğruluğunu veren model ağırlıkları kaydedilmiştir.")

heading("2.3. İki Aşamalı Sistem ve Gate Modeli", 2)
body("Tek aşamalı sınıflandırıcının ceviz dışı görüntüleri reddedememesi sorununu gidermek "
     "amacıyla, sınıflandırma sürecinin önüne bir doğrulama aşaması eklenmiştir. Önerilen iki "
     "aşamalı sistemin akışı Şekil 2'de gösterilmiştir.")
add_figure("figures/sekil2_akis.png",
           "Şekil 2. İki aşamalı sınıflandırma akış şeması", width_cm=9.5)
body_rich([("Birinci aşama (Gate / Kapı modeli): ", True, False),
           ("Görüntünün ceviz yaprağı olup olmadığına karar veren ikili (binary) bir "
            "sınıflandırıcıdır. Model iki sınıf içerir: walnut_leaf (ceviz yaprağı) ve "
            "not_walnut_leaf (ceviz değil). Bu modelin ürettiği “ceviz yaprağı” olasılığı, "
            "önceden belirlenen bir eşik değerinin (%60) altında ise görüntü reddedilmekte ve "
            "ikinci aşamaya geçilmemektedir.", False, False)])
body_rich([("İkinci aşama (Hastalık modeli): ", True, False),
           ("Yalnızca birinci aşamayı geçen görüntüler, eğitilen EfficientNet-B0 hastalık "
            "modeline iletilmekte ve beş sınıf üzerinden sınıflandırılmaktadır.", False, False)])
body("Gate modelinin eğitimi için iki sınıflı bir veri kümesi oluşturulmuştur. Pozitif sınıf "
     "(walnut_leaf), mevcut eğitim kümesindeki beş sınıfa ait tüm ceviz yaprağı görüntülerinden "
     "(4.022 adet) oluşturulmuştur. Negatif sınıf (not_walnut_leaf) ise, modelin “ceviz dışı” "
     "kavramını genelleyebilmesi için çeşitlilik gözetilerek dört farklı kaynaktan derlenmiştir:")
bullet("**Imagenette** (Howard, 2019): Günlük nesne ve sahnelerden oluşan ImageNet alt kümesi "
       "(1.400 görüntü).")
bullet("**Oxford Flowers-102** (Nilsback ve Zisserman, 2008): Çiçek ve bitki görüntüleri (1.400 "
       "görüntü). Modelin her yeşil bitkiyi ceviz yaprağı sanmasını önlemek amacıyla eklenmiştir.")
bullet("**Imagewoof** (Howard, 2019): Hayvan ve kürk dokularından oluşan ImageNet alt kümesi "
       "(800 görüntü).")
bullet("**Sentetik koyu dokular:** Çalışmanın motivasyonunu oluşturan, kahverengi ve siyah "
       "tonlarda programatik olarak üretilmiş 500 doku görüntüsü.")
body("Toplamda 4.100 negatif görüntü elde edilmiş ve veri kümesi pozitif sınıfla yaklaşık dengeli "
     "tutulmuştur. Gate modelinin eğitim ayarları Tablo 3'te özetlenmiştir.")
make_table(
    ["Parametre", "Değer"],
    [["Mimari", "EfficientNet-B0 (önceden eğitilmiş)"],
     ["Giriş boyutu", "224 × 224"],
     ["Yığın boyutu (batch size)", "32"],
     ["Dönem sayısı (epoch)", "15"],
     ["Öğrenme oranı", "0,001 (Adam)"],
     ["Yitim fonksiyonu", "Çapraz entropi"],
     ["Veri bölünmesi", "%70 eğitim / %15 doğrulama / %15 test"],
     ["Pozitif / Negatif örnek", "4.022 / 4.100"]],
    caption="Tablo 3. Gate modeli eğitim ve değerlendirme ayarları",
)

heading("2.4. Sistem Mimarisi", 2)
body("Geliştirilen sistem üç bileşenden oluşmaktadır (Şekil 1): (i) model eğitimi ve çıkarım "
     "katmanı, (ii) sunucu tarafı API ve (iii) mobil istemci.")
add_figure("figures/sekil1_mimari.png",
           "Şekil 1. Genel sistem mimarisi", width_cm=15.0)
body("Sunucu tarafı, Python programlama dili ve FastAPI çatısı kullanılarak geliştirilmiştir. "
     "API, görüntü yüklemeyi kabul eden bir /predict uç noktası sunmaktadır. Bu uç noktaya bir "
     "görüntü gönderildiğinde, görüntü önce gate modelinden geçirilmekte; ceviz yaprağı olarak "
     "doğrulanması durumunda hastalık modeline iletilmektedir. Görüntü reddedildiğinde sunucu, "
     "HTTP 422 durum koduyla birlikte kullanıcıyı bilgilendiren bir mesaj döndürmektedir. Başarılı "
     "tahminlerde ise hastalık adı, güven değeri, hastalık açıklaması, belirtiler, tedavi "
     "önerileri ve tüm sınıflara ait olasılıklar JSON biçiminde döndürülmektedir.")
body("Mobil uygulama, çapraz platform geliştirme imkânı sunan Flutter çatısı ile geliştirilmiştir. "
     "Kullanıcı, kameradan veya galeriden bir görüntü seçmekte; uygulama bu görüntüyü API'ye "
     "göndermekte ve dönen sonucu kullanıcı dostu bir arayüzde görüntülemektedir. Görüntünün "
     "reddedilmesi durumunda kullanıcıya “Ceviz yaprağı tespit edilemedi” uyarısı "
     "gösterilmektedir. Uygulamanın örnek ekran görüntüleri Şekil 5'te verilmiştir. Şekilde "
     "sırasıyla; (a) hastalıklı bir ceviz yaprağının tespit edilmesi ve hastalık bilgisinin "
     "sunulması, (b) tüm sınıflara ait olasılıkların listelenmesi ve (c) ceviz yaprağı içermeyen "
     "(kahverengi/ahşap zeminli) bir görüntünün gate aşamasında reddedilmesi görülmektedir. "
     "Özellikle (c) durumu, önerilen iki aşamalı yaklaşımın gerçek dünya koşullarındaki etkinliğini "
     "doğrulamaktadır.")
add_app_screenshots(
    ["figures/uygulama1.jpeg", "figures/uygulama2.jpeg", "figures/uygulama3.jpeg"],
    "Şekil 5. Mobil uygulama ekran görüntüleri: (a) hastalık tespiti, "
    "(b) tüm tahminler, (c) ceviz dışı görüntünün reddedilmesi",
    width_cm=15.0,
)
body("Tüm modeller PyTorch derin öğrenme kütüphanesi (Paszke vd., 2019) kullanılarak geliştirilmiş "
     "ve eğitim, CUDA destekli bir grafik işlem birimi (GPU) üzerinde gerçekleştirilmiştir.")

# ÜÇÜNCÜ BÖLÜM
page_break()
heading_center("ÜÇÜNCÜ BÖLÜM", size=13)
heading1_center("BULGULAR VE TARTIŞMA")
heading("3. Hastalık Sınıflandırma Modellerinin Karşılaştırılması", 1)
body("Çalışmada MobileNetV2, ResNet50 ve EfficientNet-B0 olmak üzere üç farklı evrişimli sinir "
     "ağı mimarisi, aynı veri kümesi ve aynı eğitim koşulları altında transfer öğrenme yöntemiyle "
     "eğitilmiş ve test kümesi üzerinde değerlendirilmiştir. Elde edilen sonuçlar Tablo 2'de "
     "sunulmuştur.")
make_table(
    ["Model", "Doğrulama Doğruluğu (%)", "Test Doğruluğu (%)", "Eğitim Süresi (dk)"],
    [["MobileNetV2", "≈99,00", "98,41", "≈25"],
     ["ResNet50", "96,85", "97,22", "≈17,5"],
     ["EfficientNet-B0", "99,00", "**99,31**", "≈17"]],
    caption="Tablo 2. Hastalık sınıflandırma modellerinin karşılaştırılması",
)
body("Tablo 2 incelendiğinde, her üç modelin de yüksek başarım sağladığı, ancak en yüksek test "
     "doğruluğunu %99,31 ile EfficientNet-B0 modelinin elde ettiği görülmektedir. MobileNetV2 "
     "%98,41 test doğruluğu ile ikinci, ResNet50 ise %97,22 ile üçüncü sırada yer almıştır. "
     "MobileNetV2 hafif bir mimari olmasına karşın en uzun eğitim süresine (yaklaşık 25 dakika) "
     "sahip olmuştur. EfficientNet-B0, hem en yüksek doğruluğu hem de görece kısa eğitim süresini "
     "bir arada sunmuştur. Bu sonuç, EfficientNet mimarisinin bileşik ölçekleme yaklaşımının "
     "verimliliğini doğrular niteliktedir (Tan ve Le, 2019). Belirtilen üstünlükleri nedeniyle "
     "EfficientNet-B0, sistemin hastalık sınıflandırma modeli olarak seçilmiştir.")
body("Seçilen EfficientNet-B0 modelinin eğitim süreci boyunca eğitim ve doğrulama kümeleri "
     "üzerindeki kayıp (loss) ve doğruluk (accuracy) değerlerinin değişimi Şekil 3'te verilmiştir. "
     "Grafiklerde, eğitim ilerledikçe kaybın azaldığı ve doğruluğun yükselerek kararlı bir "
     "düzeye ulaştığı, eğitim ve doğrulama eğrilerinin birbirine yakın seyretmesi nedeniyle "
     "belirgin bir aşırı öğrenme (overfitting) gözlenmediği görülmektedir.")
add_figure("models/graph_efficientnet.png",
           "Şekil 3. EfficientNet-B0 hastalık modeli eğitim grafikleri", width_cm=15.0)

heading("3.1. Tek Aşamalı Sistemin Sınırlılığı", 2)
body("Seçilen EfficientNet-B0 modeli, test kümesindeki ceviz yaprağı görüntülerinde yüksek "
     "doğruluk sağlamasına karşın, sisteme ceviz yaprağı içermeyen görüntüler verildiğinde "
     "tutarsız davranış sergilemiştir. Özellikle kahverengi ve siyah tonların baskın olduğu "
     "ilgisiz görüntüler, model tarafından yüksek güven değerleriyle (çoğunlukla %90'ın üzerinde) "
     "bir hastalık sınıfına atanmıştır. Bu davranışın, Softmax tabanlı kapalı küme "
     "sınıflandırmanın dağılım dışı girdilere karşı güvenilir olmamasından kaynaklandığı "
     "değerlendirilmiştir (Hendrycks ve Gimpel, 2017). Yalnızca güven eşiği uygulamanın bu sorunu "
     "çözmediği; çünkü modelin yanlış kararlarında dahi yüksek güven ürettiği gözlemlenmiştir.")

heading("3.2. Gate Modelinin Başarımı", 2)
body("Önerilen gate modeli, 15 dönem boyunca eğitilmiş ve daha ilk dönemden itibaren yüksek "
     "doğruluğa ulaşmıştır. Modelin başarım sonuçları Tablo 4'te verilmiştir.")
make_table(
    ["Metrik", "Değer"],
    [["En iyi doğrulama doğruluğu", "%99,92"],
     ["Test doğruluğu", "%99,92"],
     ["Eğitim süresi", "14,78 dk"],
     ["Pozitif örnek sayısı", "4.022"],
     ["Negatif örnek sayısı", "4.100"]],
    caption="Tablo 4. Gate modelinin başarım sonuçları",
)
body("Gate modelinin %99,92 gibi çok yüksek bir test doğruluğuna ulaşması, “ceviz yaprağı / ceviz "
     "değil” ayrımının görsel olarak belirgin bir görev olmasıyla açıklanabilir. Ceviz yaprağının "
     "doku, damar yapısı ve genel görünümü, negatif sınıftaki nesne, çiçek, hayvan ve soyut doku "
     "görüntülerinden kolaylıkla ayrışmaktadır. Bu durum, hastalık ayrımı gibi daha ince bir "
     "görevin ayrı bir modelde tutulmasının da gerekçesini oluşturmaktadır. Gate modelinin eğitim "
     "süreci boyunca elde edilen kayıp ve doğruluk grafikleri Şekil 4'te sunulmuştur.")
add_figure("models/graph_gate.png",
           "Şekil 4. Gate modeli eğitim grafikleri", width_cm=15.0)

heading("3.3. İki Aşamalı Sistemin Uçtan Uca Değerlendirilmesi", 2)
body("Geliştirilen iki aşamalı sistem, hem gerçek ceviz yaprağı görüntülerini hem de çeşitli "
     "ceviz dışı görüntüleri içeren karma bir test kümesiyle uçtan uca değerlendirilmiştir. Her "
     "gruptan rastgele seçilen beşer görüntü ile yapılan değerlendirmenin sonuçları Tablo 5'te "
     "sunulmuştur.")
make_table(
    ["Görüntü Grubu", "Beklenen Karar", "Doğru Sonuç"],
    [["Gerçek ceviz yaprakları (5 sınıf, 25 görüntü)", "Kabul (hastalık tahmini)", "25/25"],
     ["Sentetik koyu/kahverengi dokular (5 görüntü)", "Ret", "5/5"],
     ["Çiçek görüntüleri (5 görüntü)", "Ret", "5/5"],
     ["Günlük nesneler (5 görüntü)", "Ret", "5/5"],
     ["Hayvan görüntüleri (5 görüntü)", "Ret", "5/5"],
     ["**Toplam**", "—", "**45/45 (%100)**"]],
    caption="Tablo 5. İki aşamalı sistemin uçtan uca doğrulama sonuçları",
)
body("Tablo 5'te görüldüğü üzere, sistem 45 görüntünün tamamında doğru karar üretmiştir. Gerçek "
     "ceviz yaprakları yüksek güvenle kabul edilerek hastalık tahmini gerçekleştirilmiş; başta "
     "sentetik koyu/kahverengi dokular olmak üzere tüm ceviz dışı görüntüler ise “ceviz yaprağı” "
     "olasılığı %0'a yakın değerlerle reddedilmiştir. Bu sonuç, çalışmanın motivasyonunu oluşturan "
     "yanlış pozitif sorununun önerilen yaklaşımla giderildiğini göstermektedir.")
body("Sistemin canlı API üzerinden yapılan denemelerinde de tutarlı sonuçlar elde edilmiştir. "
     "Gerçek bir ceviz yaprağı görüntüsü gönderildiğinde sistem HTTP 200 durum koduyla hastalık "
     "tahminini döndürmüş; koyu/siyah bir doku veya bir çiçek görüntüsü gönderildiğinde ise HTTP "
     "422 durum koduyla görüntüyü reddederek kullanıcıyı uyarmıştır. İki modelin ardışık "
     "çalışmasının getirdiği ek gecikme, her iki modelin de hafif (EfficientNet-B0) olması "
     "nedeniyle pratikte göz ardı edilebilir düzeyde kalmıştır.")

# SONUÇ VE ÖNERİLER
page_break()
heading1_center("SONUÇ VE ÖNERİLER")
body("Bu bitirme projesinde, ceviz yaprağı görüntülerinden hastalık tespiti yapan, derin öğrenme "
     "tabanlı iki aşamalı bir sistem geliştirilmiştir. Çalışmada öncelikle MobileNetV2, ResNet50 "
     "ve EfficientNet-B0 mimarileri transfer öğrenme ile eğitilmiş ve karşılaştırılmıştır. "
     "EfficientNet-B0 modeli %99,31 test doğruluğu ile en başarılı hastalık sınıflandırıcısı "
     "olarak belirlenmiştir.")
body("Çalışmanın en önemli bulgusu, tek aşamalı bir sınıflandırıcının, ceviz yaprağı içermeyen "
     "görüntüleri (özellikle kahverengi ve siyah tonların baskın olduğu görüntüleri) yüksek "
     "güvenle bir hastalık sınıfına atadığının tespit edilmesidir. Bu sorunun, kapalı küme "
     "sınıflandırmanın doğasından kaynaklandığı ve yalnızca güven eşiğiyle çözülemeyeceği "
     "gösterilmiştir. Sorunun giderilmesi için önerilen, görüntünün ceviz yaprağı olup olmadığına "
     "karar veren ikili gate modeli, %99,92 test doğruluğuna ulaşmış ve uçtan uca değerlendirmede "
     "tüm ceviz dışı görüntüleri başarıyla reddetmiştir. Böylece sistemin gerçek dünya kullanımında "
     "daha güvenilir hâle getirildiği değerlendirilmektedir.")
body("Elde edilen sonuçlar, alan özelinde bir doğrulama aşamasının, bitki hastalığı tespit "
     "sistemlerinde yanlış pozitifleri azaltmada etkili ve pratik bir yöntem olduğunu ortaya "
     "koymaktadır. Geliştirilen sistemin bir API ve mobil uygulama üzerinden sunulması, çözümün "
     "son kullanıcı tarafından erişilebilir olmasını sağlamıştır.")
body("Gelecekte yapılabilecek çalışmalar için aşağıdaki öneriler sunulmaktadır:")
bullet("**Veri kümesinin genişletilmesi:** Özellikle örnek sayısı düşük olan sınıflar (Parmakçık "
       "Akarı) için saha koşullarında çekilmiş daha fazla görüntü toplanarak sınıf dengesizliği "
       "azaltılabilir.")
bullet("**Hastalık şiddeti tahmini:** Mevcut sistem hastalık türünü belirlemektedir; ileride "
       "hastalığın şiddet derecesini (erken/ileri evre) de tahmin eden bir katman eklenebilir.")
bullet("**Cihaz üzerinde çıkarım:** Modeller TensorFlow Lite veya ONNX biçimlerine dönüştürülerek "
       "mobil cihaz üzerinde, internet bağlantısı gerektirmeden çalıştırılabilir.")
bullet("**Açıklanabilirlik:** Grad-CAM gibi yöntemlerle modelin karar verirken yaprağın hangi "
       "bölgelerine odaklandığı görselleştirilerek sistemin yorumlanabilirliği artırılabilir.")
bullet("**Dağılım dışı tespit yöntemleri:** Gate modeline ek olarak, olasılık tabanlı dağılım "
       "dışı tespit yöntemleri (Hendrycks ve Gimpel, 2017) entegre edilerek reddetme mekanizması "
       "daha da güçlendirilebilir.")

# KAYNAKÇA
page_break()
heading1_center("KAYNAKÇA")
refs = [
    "Cimpoi, M., Maji, S., Kokkinos, I., Mohamed, S. ve Vedaldi, A. (2014). Describing textures "
    "in the wild. IEEE Conference on Computer Vision and Pattern Recognition (CVPR), 3606-3613.",
    "Deng, J., Dong, W., Socher, R., Li, L.-J., Li, K. ve Fei-Fei, L. (2009). ImageNet: A "
    "large-scale hierarchical image database. IEEE Conference on Computer Vision and Pattern "
    "Recognition (CVPR), 248-255.",
    "Ferentinos, K. P. (2018). Deep learning models for plant disease detection and diagnosis. "
    "Computers and Electronics in Agriculture, 145, 311-318.",
    "He, K., Zhang, X., Ren, S. ve Sun, J. (2016). Deep residual learning for image recognition. "
    "IEEE Conference on Computer Vision and Pattern Recognition (CVPR), 770-778.",
    "Hendrycks, D. ve Gimpel, K. (2017). A baseline for detecting misclassified and "
    "out-of-distribution examples in neural networks. International Conference on Learning "
    "Representations (ICLR).",
    "Howard, J. (2019). Imagenette ve Imagewoof veri kümeleri. fast.ai. "
    "https://github.com/fastai/imagenette (Erişim tarihi: 29.05.2026).",
    "Kingma, D. P. ve Ba, J. (2015). Adam: A method for stochastic optimization. International "
    "Conference on Learning Representations (ICLR).",
    "Krizhevsky, A., Sutskever, I. ve Hinton, G. E. (2012). ImageNet classification with deep "
    "convolutional neural networks. Advances in Neural Information Processing Systems (NeurIPS), "
    "25, 1097-1105.",
    "LeCun, Y., Bengio, Y. ve Hinton, G. (2015). Deep learning. Nature, 521(7553), 436-444.",
    "Mohanty, S. P., Hughes, D. P. ve Salathé, M. (2016). Using deep learning for image-based "
    "plant disease detection. Frontiers in Plant Science, 7, 1419.",
    "Nilsback, M.-E. ve Zisserman, A. (2008). Automated flower classification over a large number "
    "of classes. Indian Conference on Computer Vision, Graphics & Image Processing, 722-729.",
    "Pan, S. J. ve Yang, Q. (2010). A survey on transfer learning. IEEE Transactions on Knowledge "
    "and Data Engineering, 22(10), 1345-1359.",
    "Paszke, A., Gross, S., Massa, F., Lerer, A., Bradbury, J., Chanan, G. … Chintala, S. (2019). "
    "PyTorch: An imperative style, high-performance deep learning library. Advances in Neural "
    "Information Processing Systems (NeurIPS), 32, 8024-8035.",
    "Russakovsky, O., Deng, J., Su, H., Krause, J., Satheesh, S., Ma, S. … Fei-Fei, L. (2015). "
    "ImageNet large scale visual recognition challenge. International Journal of Computer Vision, "
    "115(3), 211-252.",
    "Sandler, M., Howard, A., Zhu, M., Zhmoginov, A. ve Chen, L.-C. (2018). MobileNetV2: Inverted "
    "residuals and linear bottlenecks. IEEE Conference on Computer Vision and Pattern Recognition "
    "(CVPR), 4510-4520.",
    "Simonyan, K. ve Zisserman, A. (2015). Very deep convolutional networks for large-scale image "
    "recognition. International Conference on Learning Representations (ICLR).",
    "Tan, M. ve Le, Q. (2019). EfficientNet: Rethinking model scaling for convolutional neural "
    "networks. International Conference on Machine Learning (ICML), 6105-6114.",
]
for r in refs:
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.JUSTIFY
    pf = p.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(0)
    pf.space_after = Pt(6)
    pf.left_indent = Cm(1)
    pf.first_line_indent = Cm(-1)  # asılı girinti
    run = p.add_run(r)
    _set_run(run, size=12)

# EKLER
page_break()
heading1_center("EKLER")


def ek_title(text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    p.paragraph_format.line_spacing = 1.0
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text)
    _set_run(r, size=12, bold=True)


def code_block(lines, size=9):
    for ln in lines:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.LEFT
        pf = p.paragraph_format
        pf.line_spacing = 1.0
        pf.space_before = Pt(0)
        pf.space_after = Pt(0)
        pf.left_indent = Cm(1)
        r = p.add_run(ln if ln else " ")
        r.font.name = "Courier New"
        r.font.size = Pt(size)
        rpr = r._element.get_or_add_rPr()
        rf = rpr.find(qn("w:rFonts"))
        if rf is None:
            rf = OxmlElement("w:rFonts"); rpr.append(rf)
        rf.set(qn("w:ascii"), "Courier New"); rf.set(qn("w:hAnsi"), "Courier New")


ek_title("Ek-1. Örnek API Yanıtı (/predict uç noktası)")
body("Aşağıda, bir ceviz yaprağı görüntüsü gönderildiğinde API tarafından döndürülen "
     "başarılı yanıt (HTTP 200) örneği verilmiştir:", indent=False, justify=False,
     space_before=2, space_after=4)
code_block([
    "{",
    '  "success": true,',
    '  "disease_key": "Walnut_Blotch",',
    '  "disease_name": "Ceviz Yaprak Leke Hastalığı",',
    '  "confidence": 99.96,',
    '  "severity": "Orta",',
    '  "is_walnut_leaf": true,',
    '  "gate_confidence": 99.99,',
    '  "all_predictions": {',
    '    "Walnut_Anthracnose": 0.02,',
    '    "Walnut_Blotch": 99.96,',
    '    "Walnut_Gall_Mite": 0.0,',
    '    "Walnut_Normal": 0.0,',
    '    "Walnut_Shot_hole": 0.01',
    "  }",
    "}",
])
body("Ceviz yaprağı içermeyen bir görüntü gönderildiğinde ise gate aşaması görüntüyü "
     "reddeder ve HTTP 422 koduyla aşağıdaki yanıt döner:", indent=False, justify=False,
     space_before=6, space_after=4)
code_block([
    "{",
    '  "detail": "Görüntüde ceviz yaprağı tespit edilemedi',
    '             (ceviz yaprağı olasılığı: %0.0).',
    '             Lütfen net bir ceviz yaprağı fotoğrafı çekin."',
    "}",
])

ek_title("Ek-2. Proje Dosya Yapısı ve Açıklamaları")
code_block([
    "bitirme_prj/",
    "├─ train.py               Hastalık modeli eğitimi (MobileNetV2/ResNet50/",
    "│                         EfficientNet-B0)",
    "├─ train_gate.py          Gate (ceviz yaprağı mı?) modeli eğitimi",
    "├─ download_negatives.py  Negatif (ceviz dışı) veri setinin hazırlanması",
    "├─ test_pipeline.py       İki aşamalı sistemin sunucusuz doğrulanması",
    "├─ data/                  Eğitim, test ve negatif görüntüler",
    "├─ models/                Eğitilmiş modeller (.pth) ve sonuç dosyaları",
    "├─ backend/",
    "│  ├─ main.py             FastAPI sunucu — iki aşamalı çıkarım (gate+hastalık)",
    "│  └─ models/             Dağıtılan gate ve hastalık modelleri",
    "└─ walnut_app/",
    "   └─ lib/main.dart       Flutter mobil uygulama arayüzü",
])

# ÖZGEÇMİŞ
page_break()
heading1_center("ÖZGEÇMİŞ")
body("", indent=False, space_before=0, space_after=6)


def cv_field(label, value):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.LEFT
    pf = p.paragraph_format
    pf.line_spacing = 1.0
    pf.space_before = Pt(4)
    pf.space_after = Pt(4)
    pf.left_indent = Cm(1)
    pf.tab_stops.add_tab_stop(Cm(5.5))
    r1 = p.add_run(label); _set_run(r1, 12)
    r2 = p.add_run("\t: " + value); _set_run(r2, 12)


cv_field("Adı Soyadı", "Mert Ali KELEŞ")
cv_field("Yabancı Dil", "İngilizce")
cv_field("Doğum Yeri ve Yılı", "Trabzon / 2005")
cv_field("E-Posta", "kelesmertali13@gmail.com")

body("", indent=False, space_before=4, space_after=0)

# Eğitim ve Mesleki Geçmişi (altı çizili, kalın başlık)
_pe = doc.add_paragraph()
_pe.alignment = WD_ALIGN_PARAGRAPH.LEFT
_pe.paragraph_format.line_spacing = 1.0
_pe.paragraph_format.left_indent = Cm(1)
_pe.paragraph_format.space_before = Pt(6)
_pe.paragraph_format.space_after = Pt(4)
_re = _pe.add_run("Eğitim ve Mesleki Geçmişi:")
_set_run(_re, 12, bold=True)
_re.underline = True

for _line in [
    "2026, Samsun Üniversitesi, Mühendislik Fakültesi, Yazılım Mühendisliği Bölümü (Lisans)",
]:
    _pb = doc.add_paragraph(style="List Bullet")
    _pb.paragraph_format.line_spacing = 1.0
    _pb.paragraph_format.space_before = Pt(2)
    _pb.paragraph_format.space_after = Pt(2)
    _rb = _pb.add_run(_line)
    _set_run(_rb, 12)

# Word, belgeyi açınca alanları (İçindekiler) otomatik güncellesin
_settings = doc.settings.element
_upd = _settings.find(qn("w:updateFields"))
if _upd is None:
    _upd = OxmlElement("w:updateFields")
    _settings.append(_upd)
_upd.set(qn("w:val"), "true")

doc.save("FINAL_RAPOR.docx")
print("OK -> FINAL_RAPOR.docx")
