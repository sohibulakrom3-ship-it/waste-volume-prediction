from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor


ROOT = Path(__file__).resolve().parents[1]
OUT_DIR = ROOT / "docs_completed"
OUTPUT = OUT_DIR / "PROJECT PEMROGRAMAN PYTHON - LENGKAP.docx"
REPORTS = ROOT / "reports"
ASSETS = OUT_DIR / "assets"

GREEN_DARK = "064E3B"
GREEN = "159947"
GREEN_LIGHT = "E9F7EE"
MINT = "F3FBF6"
TEXT = "0F172A"
MUTED = "475569"
LINE = "D7E3DC"
WHITE = "FFFFFF"


def shade_cell(cell, fill):
    tc_pr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tc_pr.append(shd)


def set_cell_text_color(cell, color):
    for paragraph in cell.paragraphs:
        for run in paragraph.runs:
            run.font.color.rgb = RGBColor.from_string(color)


def set_cell_padding(cell, top="90", start="110", bottom="90", end="110"):
    tc_pr = cell._tc.get_or_add_tcPr()
    tc_mar = tc_pr.first_child_found_in("w:tcMar")
    if tc_mar is None:
        tc_mar = OxmlElement("w:tcMar")
        tc_pr.append(tc_mar)
    for m, v in {"top": top, "start": start, "bottom": bottom, "end": end}.items():
        node = tc_mar.find(qn(f"w:{m}"))
        if node is None:
            node = OxmlElement(f"w:{m}")
            tc_mar.append(node)
        node.set(qn("w:w"), v)
        node.set(qn("w:type"), "dxa")


def set_table_fixed(table, widths):
    table.autofit = False
    tbl_pr = table._tbl.tblPr
    layout = OxmlElement("w:tblLayout")
    layout.set(qn("w:type"), "fixed")
    tbl_pr.append(layout)
    for row in table.rows:
        for idx, width in enumerate(widths):
            row.cells[idx].width = Inches(width)
            row.cells[idx].vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            set_cell_padding(row.cells[idx])


def style_table(table, widths, header_fill=GREEN_DARK):
    table.style = "Table Grid"
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    set_table_fixed(table, widths)
    for cell in table.rows[0].cells:
        shade_cell(cell, header_fill)
        for paragraph in cell.paragraphs:
            paragraph.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in paragraph.runs:
                run.font.bold = True
                run.font.color.rgb = RGBColor.from_string(WHITE)
    for row_idx, row in enumerate(table.rows[1:], start=1):
        fill = "FFFFFF" if row_idx % 2 else MINT
        for cell in row.cells:
            shade_cell(cell, fill)


def add_paragraph(doc, text="", style=None, bold_prefix=None):
    p = doc.add_paragraph(style=style)
    if bold_prefix and text.startswith(bold_prefix):
        run = p.add_run(bold_prefix)
        run.bold = True
        p.add_run(text[len(bold_prefix):])
    else:
        p.add_run(text)
    return p


def add_bullets(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Bullet")
        p.add_run(item)


def add_numbers(doc, items):
    for item in items:
        p = doc.add_paragraph(style="List Number")
        p.add_run(item)


def add_caption(doc, text):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run(text)
    run.italic = True
    run.font.size = Pt(9)
    run.font.color.rgb = RGBColor.from_string(MUTED)


def add_section_title(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10)
    p.paragraph_format.space_after = Pt(8)
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(16)
    run.font.color.rgb = RGBColor.from_string(GREEN_DARK)
    return p


def add_subtitle(doc, text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after = Pt(4)
    run = p.add_run(text)
    run.bold = True
    run.font.size = Pt(12)
    run.font.color.rgb = RGBColor.from_string(GREEN_DARK)
    return p


def add_image_if_exists(doc, image_path, caption, width=6.0):
    if image_path.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        run = p.add_run()
        run.add_picture(str(image_path), width=Inches(width))
        add_caption(doc, caption)
    else:
        add_paragraph(doc, f"[Gambar tidak ditemukan: {image_path.name}]", style="Intense Quote")


def configure_document(doc):
    section = doc.sections[0]
    section.top_margin = Inches(0.8)
    section.bottom_margin = Inches(0.75)
    section.left_margin = Inches(0.85)
    section.right_margin = Inches(0.85)

    styles = doc.styles
    normal = styles["Normal"]
    normal.font.name = "Calibri"
    normal._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
    normal.font.size = Pt(11)
    normal.font.color.rgb = RGBColor.from_string(TEXT)
    normal.paragraph_format.space_after = Pt(6)
    normal.paragraph_format.line_spacing = 1.12

    for name, size, color in [
        ("Heading 1", 16, GREEN_DARK),
        ("Heading 2", 13, GREEN_DARK),
        ("Heading 3", 11.5, GREEN),
    ]:
        style = styles[name]
        style.font.name = "Calibri"
        style._element.rPr.rFonts.set(qn("w:eastAsia"), "Calibri")
        style.font.size = Pt(size)
        style.font.bold = True
        style.font.color.rgb = RGBColor.from_string(color)
        style.paragraph_format.space_before = Pt(10)
        style.paragraph_format.space_after = Pt(5)

    footer = section.footer.paragraphs[0]
    footer.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = footer.add_run("Sistem Prediksi Volume Sampah - Proyek Pemrograman Python")
    run.font.size = Pt(8)
    run.font.color.rgb = RGBColor.from_string(MUTED)


def build_doc():
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    doc = Document()
    configure_document(doc)

    # Cover
    for _ in range(2):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("SISTEM PREDIKSI VOLUME SAMPAH KOTA\n")
    r.bold = True
    r.font.size = Pt(17)
    r.font.color.rgb = RGBColor.from_string(GREEN_DARK)
    r = p.add_run("MENGGUNAKAN ALGORITMA RANDOM FOREST DAN XGBOOST\n")
    r.bold = True
    r.font.size = Pt(17)
    r.font.color.rgb = RGBColor.from_string(GREEN_DARK)
    r = p.add_run("UNTUK OPTIMASI PENGANGKUTAN SAMPAH")
    r.bold = True
    r.font.size = Pt(17)
    r.font.color.rgb = RGBColor.from_string(GREEN_DARK)

    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("LAPORAN PROJECT PEMROGRAMAN PYTHON")
    r.bold = True
    r.font.size = Pt(13)

    doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("Disusun oleh:")
    r.bold = True
    authors = [
        "Abdul Hafiz",
        "Frisma Verga Sagita",
        "Miftakh Arizka Rahmasari",
        "Muhammad Sohibul Akrom",
        "Saifa Feni Sinaga",
    ]
    for author in authors:
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run(author)

    for _ in range(4):
        doc.add_paragraph()
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    r = p.add_run("PRODI TEKNIK INFORMATIKA\nTAHUN 2025/2026\nUNIVERSITAS MUHAMMADIYAH CILEUNGSI")
    r.bold = True
    r.font.size = Pt(12)

    doc.add_page_break()

    add_section_title(doc, "RINGKASAN PROYEK")
    add_paragraph(
        doc,
        "Project ini menghasilkan aplikasi prediksi volume sampah berbasis Python "
        "yang dapat membantu Dinas Lingkungan Hidup dalam memperkirakan kebutuhan "
        "pengangkutan sampah harian, mingguan, dan bulanan. Sistem menggunakan data "
        "historis volume sampah beserta faktor cuaca, kalender, kepadatan penduduk, "
        "dan tingkat event untuk melatih model Random Forest serta XGBoost.",
    )
    add_paragraph(
        doc,
        "Aplikasi yang dibuat terdiri dari dashboard Streamlit, API FastAPI, modul "
        "pemrosesan data, modul pelatihan model, modul prediksi, laporan evaluasi, "
        "dan visualisasi grafik. Berdasarkan hasil evaluasi, model terbaik adalah "
        "XGBoost dengan MAE 5,9872 ton, RMSE 7,5594 ton, R2 Score 0,6640, dan MAPE 7,05%.",
    )

    table = doc.add_table(rows=1, cols=2)
    hdr = table.rows[0].cells
    hdr[0].text = "Komponen"
    hdr[1].text = "Keterangan"
    rows = [
        ("Nama aplikasi", "Sistem Prediksi Volume Sampah"),
        ("Platform antarmuka", "Streamlit dashboard dengan tema hijau sesuai konteks lingkungan"),
        ("Backend API", "FastAPI untuk endpoint kesehatan sistem, prediksi, dan informasi model"),
        ("Model machine learning", "Random Forest Regressor dan XGBoost Regressor"),
        ("Model terbaik", "XGBoost"),
        ("Data", "1.827 data harian periode 2020-01-01 sampai 2024-12-31"),
        ("Output utama", "Prediksi volume sampah, rekomendasi armada, grafik analisis, dan performa model"),
    ]
    for a, b in rows:
        cells = table.add_row().cells
        cells[0].text = a
        cells[1].text = b
    style_table(table, [1.9, 5.6])

    doc.add_page_break()

    add_section_title(doc, "BAB I PENDAHULUAN")
    add_subtitle(doc, "1.1 Pendahuluan")
    add_paragraph(
        doc,
        "Pengelolaan sampah merupakan salah satu tantangan penting di wilayah perkotaan. "
        "Volume sampah yang berubah setiap hari membuat proses penentuan jumlah armada, "
        "jadwal pengangkutan, dan alokasi petugas menjadi tidak selalu efisien. Apabila "
        "estimasi volume terlalu rendah, penumpukan sampah dapat terjadi. Sebaliknya, "
        "apabila estimasi terlalu tinggi, biaya operasional menjadi boros karena jumlah "
        "armada yang dikerahkan tidak sebanding dengan kebutuhan lapangan.",
    )
    add_paragraph(
        doc,
        "Perkembangan Artificial Intelligence dan Machine Learning memungkinkan data "
        "historis digunakan untuk membuat prediksi yang lebih terukur. Dalam proyek ini, "
        "algoritma Random Forest dan XGBoost digunakan untuk mempelajari pola volume "
        "sampah berdasarkan suhu, curah hujan, kelembaban, hari libur, akhir pekan, "
        "kepadatan penduduk, tingkat event, dan fitur waktu.",
    )
    add_paragraph(
        doc,
        "Sistem ini dibangun dalam bentuk aplikasi dashboard agar hasil prediksi mudah "
        "dibaca oleh pengguna non-teknis. Dashboard menampilkan prediksi hari ini, "
        "prediksi mingguan, prediksi bulanan, grafik tren, distribusi wilayah, faktor "
        "yang memengaruhi volume sampah, serta laporan performa model.",
    )

    add_subtitle(doc, "1.2 Permasalahan Sistem Manual")
    add_paragraph(
        doc,
        "Pada sistem manual, pengangkutan sampah sering disusun berdasarkan jadwal tetap "
        "atau pengalaman petugas. Cara ini mudah diterapkan, tetapi kurang adaptif saat "
        "terjadi perubahan kondisi seperti cuaca ekstrem, hari libur, akhir pekan, atau "
        "event tertentu yang dapat meningkatkan volume sampah.",
    )
    add_numbers(
        doc,
        [
            "Ketidakpastian volume sampah harian menyebabkan penentuan jumlah armada tidak optimal.",
            "Jadwal pengangkutan yang statis sulit menyesuaikan kondisi cuaca, kalender, dan kegiatan masyarakat.",
            "Data historis belum dimanfaatkan secara maksimal untuk membantu pengambilan keputusan.",
            "Evaluasi kebutuhan armada masih membutuhkan proses manual dan rawan keterlambatan.",
            "Pemantauan performa prediksi belum memiliki dashboard yang mudah dipahami.",
        ],
    )

    add_subtitle(doc, "1.3 Kebutuhan Sistem")
    add_paragraph(
        doc,
        "Berdasarkan permasalahan tersebut, sistem membutuhkan beberapa fungsi utama "
        "yang saling terintegrasi dari proses data sampai tampilan pengguna.",
    )
    table = doc.add_table(rows=1, cols=3)
    table.rows[0].cells[0].text = "Kebutuhan"
    table.rows[0].cells[1].text = "Deskripsi"
    table.rows[0].cells[2].text = "Implementasi"
    rows = [
        ("Input data", "Menerima fitur cuaca, kalender, kepadatan penduduk, dan tingkat event.", "Form prediksi harian serta dataset historis CSV"),
        ("Prediksi", "Menghasilkan estimasi volume sampah dalam satuan ton.", "Model XGBoost/Random Forest tersimpan di folder models"),
        ("Periode prediksi", "Mendukung prediksi harian, mingguan, dan bulanan.", "Menu Prediksi Harian, Mingguan, dan Bulanan"),
        ("Dashboard", "Menampilkan ringkasan, grafik, dan riwayat prediksi.", "Streamlit dashboard"),
        ("Evaluasi model", "Menampilkan metrik MAE, RMSE, R2, dan MAPE.", "Halaman Model & Performa dan laporan evaluasi"),
        ("API", "Menyediakan akses prediksi untuk integrasi sistem lain.", "FastAPI di folder api"),
    ]
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].text = value
    style_table(table, [1.45, 3.1, 2.95])

    add_subtitle(doc, "1.4 Manfaat Sistem")
    add_bullets(
        doc,
        [
            "Membantu memperkirakan volume sampah dengan dasar data historis.",
            "Mendukung perencanaan armada agar jumlah truk lebih sesuai kebutuhan.",
            "Mengurangi risiko penumpukan sampah melalui prediksi yang lebih cepat.",
            "Memberikan visualisasi data yang mudah dibaca oleh petugas dan pengambil keputusan.",
            "Menjadi dasar pengembangan sistem pengangkutan sampah yang lebih adaptif dan berbasis data.",
        ],
    )

    add_section_title(doc, "BAB II LANDASAN TEORI")
    add_subtitle(doc, "2.1 Pengelolaan Sampah Kota")
    add_paragraph(
        doc,
        "Pengelolaan sampah kota mencakup proses pewadahan, pengumpulan, pengangkutan, "
        "pengolahan, dan pembuangan akhir. Dalam operasional harian, pengangkutan menjadi "
        "komponen penting karena berkaitan langsung dengan ketersediaan armada, biaya bahan "
        "bakar, waktu kerja petugas, serta kebersihan lingkungan.",
    )
    add_subtitle(doc, "2.2 Artificial Intelligence dan Machine Learning")
    add_paragraph(
        doc,
        "Artificial Intelligence adalah bidang ilmu komputer yang membuat sistem mampu "
        "meniru kemampuan manusia dalam menganalisis informasi dan mengambil keputusan. "
        "Machine Learning merupakan bagian dari AI yang memungkinkan komputer belajar dari "
        "data. Pada proyek ini, Machine Learning digunakan untuk mempelajari pola historis "
        "volume sampah dan menghasilkan prediksi untuk periode berikutnya.",
    )
    add_subtitle(doc, "2.3 Regresi untuk Prediksi Volume Sampah")
    add_paragraph(
        doc,
        "Prediksi volume sampah termasuk masalah regresi karena target yang diprediksi "
        "berbentuk nilai numerik kontinu, yaitu jumlah ton sampah. Model regresi menerima "
        "beberapa fitur masukan, kemudian menghasilkan satu nilai estimasi sebagai output.",
    )
    add_subtitle(doc, "2.4 Random Forest Regressor")
    add_paragraph(
        doc,
        "Random Forest Regressor adalah algoritma ensemble yang membangun banyak decision "
        "tree dan menggabungkan hasilnya untuk menghasilkan prediksi yang lebih stabil. "
        "Kelebihan algoritma ini adalah relatif kuat terhadap noise dan mampu menangani "
        "hubungan non-linear antar fitur.",
    )
    add_subtitle(doc, "2.5 XGBoost Regressor")
    add_paragraph(
        doc,
        "XGBoost Regressor adalah algoritma boosting yang membangun model secara bertahap "
        "dengan memperbaiki kesalahan model sebelumnya. Pada proyek ini, XGBoost menjadi "
        "model terbaik karena menghasilkan nilai error lebih rendah dibanding Random Forest.",
    )
    add_subtitle(doc, "2.6 Evaluasi Model")
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Metrik"
    table.rows[0].cells[1].text = "Fungsi"
    rows = [
        ("MAE", "Mengukur rata-rata selisih absolut antara nilai aktual dan prediksi."),
        ("RMSE", "Mengukur akar rata-rata kuadrat error; lebih sensitif terhadap error besar."),
        ("R2 Score", "Menunjukkan kemampuan model menjelaskan variasi data target."),
        ("MAPE", "Mengukur rata-rata persentase error terhadap nilai aktual."),
    ]
    for a, b in rows:
        cells = table.add_row().cells
        cells[0].text = a
        cells[1].text = b
    style_table(table, [1.3, 6.2])

    add_subtitle(doc, "2.7 Landasan Terkait Proyek")
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Teknologi"
    table.rows[0].cells[1].text = "Peran dalam Sistem"
    rows = [
        ("Python", "Bahasa utama untuk pengolahan data, pelatihan model, API, dan dashboard."),
        ("Pandas dan NumPy", "Pengolahan dataset, transformasi fitur, dan perhitungan numerik."),
        ("Scikit-Learn", "Pelatihan Random Forest, evaluasi, dan utilitas machine learning."),
        ("XGBoost", "Pelatihan model boosting dengan performa terbaik pada proyek ini."),
        ("Streamlit", "Pembuatan antarmuka dashboard interaktif."),
        ("FastAPI", "Pembuatan layanan API prediksi."),
        ("Joblib", "Penyimpanan dan pemuatan model terlatih."),
    ]
    for a, b in rows:
        cells = table.add_row().cells
        cells[0].text = a
        cells[1].text = b
    style_table(table, [1.55, 5.95])

    doc.add_page_break()

    add_section_title(doc, "BAB III RANCANGAN DAN DESAIN")
    add_subtitle(doc, "3.1 Flow Sistem Rancangan")
    add_paragraph(
        doc,
        "Alur sistem dirancang mulai dari pengumpulan data sampai hasil prediksi ditampilkan "
        "di dashboard. Flow ini menjadi dasar hubungan antar modul pada aplikasi.",
    )
    table = doc.add_table(rows=1, cols=3)
    table.rows[0].cells[0].text = "No"
    table.rows[0].cells[1].text = "Tahap"
    table.rows[0].cells[2].text = "Penjelasan"
    rows = [
        ("1", "Dataset historis", "Sistem menggunakan data harian volume sampah dan faktor pendukung periode 2020-2024."),
        ("2", "Preprocessing", "Data tanggal diubah menjadi fitur day, month, year, day_of_week, week_of_year, is_month_start, dan is_month_end."),
        ("3", "Pembagian data", "Data dibagi secara kronologis: data lama untuk pelatihan dan data terbaru untuk pengujian."),
        ("4", "Pelatihan model", "Random Forest dan XGBoost dilatih menggunakan fitur cuaca, kalender, penduduk, event, dan waktu."),
        ("5", "Evaluasi model", "Model dibandingkan dengan MAE, RMSE, R2 Score, dan MAPE."),
        ("6", "Penyimpanan model", "Model terbaik dan metadata disimpan di folder models agar dapat digunakan ulang."),
        ("7", "Prediksi aplikasi", "Dashboard dan API memuat model untuk menghasilkan prediksi harian, mingguan, dan bulanan."),
        ("8", "Output keputusan", "Sistem menampilkan prediksi volume, grafik analisis, riwayat, faktor pengaruh, dan rekomendasi armada."),
    ]
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].text = value
    style_table(table, [0.45, 1.65, 5.4])

    add_subtitle(doc, "3.2 Implementasi Sistem")
    add_paragraph(
        doc,
        "Implementasi aplikasi dibagi menjadi beberapa folder agar fungsi data, model, API, "
        "dan antarmuka lebih mudah dikelola. Struktur ini juga memudahkan pengujian karena "
        "setiap bagian memiliki tanggung jawab yang jelas.",
    )
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "File/Folder"
    table.rows[0].cells[1].text = "Fungsi"
    rows = [
        ("data/raw/waste_dataset.csv", "Dataset historis volume sampah dan fitur pendukung."),
        ("src/data_generator.py", "Membuat atau menyiapkan data awal untuk kebutuhan proyek."),
        ("src/preprocess.py", "Membersihkan data dan membentuk fitur waktu."),
        ("src/train_model.py", "Melatih Random Forest dan XGBoost."),
        ("src/evaluate.py", "Menghasilkan laporan evaluasi dan grafik performa."),
        ("src/predict.py", "Memuat model dan menjalankan prediksi."),
        ("dashboard/app.py", "Dashboard Streamlit dengan tampilan hijau sesuai tema lingkungan."),
        ("api/main.py", "Layanan API untuk integrasi prediksi."),
        ("models/", "Penyimpanan model, scaler/encoder bila dibutuhkan, dan metadata."),
        ("reports/", "Laporan evaluasi, grafik feature importance, dan grafik aktual vs prediksi."),
    ]
    for a, b in rows:
        cells = table.add_row().cells
        cells[0].text = a
        cells[1].text = b
    style_table(table, [2.35, 5.15])

    add_subtitle(doc, "3.3 Rancangan Layar/GUI")
    add_paragraph(
        doc,
        "Antarmuka dibuat menggunakan Streamlit dengan tema hijau agar sesuai dengan konteks "
        "lingkungan dan pengelolaan sampah. Sidebar berisi navigasi utama, sedangkan area "
        "konten menampilkan kartu ringkasan, grafik, form prediksi, tabel, dan laporan model.",
    )
    table = doc.add_table(rows=1, cols=3)
    table.rows[0].cells[0].text = "Halaman"
    table.rows[0].cells[1].text = "Isi Tampilan"
    table.rows[0].cells[2].text = "Tujuan"
    rows = [
        ("Dashboard", "Kartu prediksi hari ini, minggu ini, bulan ini, grafik harian, faktor pengaruh, distribusi wilayah, performa model, dan riwayat prediksi.", "Memberikan ringkasan cepat kondisi sistem."),
        ("Prediksi Harian", "Form input tanggal, suhu, curah hujan, kelembaban, hari libur, akhir pekan, kepadatan penduduk, dan event.", "Menghasilkan prediksi satu hari dan rekomendasi armada."),
        ("Prediksi Mingguan", "Prediksi beberapa hari ke depan dan ringkasan total mingguan.", "Mendukung perencanaan operasional mingguan."),
        ("Prediksi Bulanan", "Estimasi volume dalam satu bulan.", "Mendukung perencanaan anggaran dan armada bulanan."),
        ("Data Historis", "Preview dataset, statistik deskriptif, dan grafik analisis data.", "Memudahkan pengecekan pola data."),
        ("Faktor Influensi", "Analisis feature importance dan pengaruh faktor cuaca/kalender.", "Menjelaskan faktor yang paling berperan."),
        ("Model & Performa", "Laporan evaluasi, tabel perbandingan model, grafik feature importance, dan aktual vs prediksi.", "Memantau kualitas model."),
        ("Pengaturan", "Tentang sistem, latar belakang, solusi AI, manfaat, dan target pengguna.", "Dokumentasi singkat di dalam aplikasi."),
    ]
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].text = value
    style_table(table, [1.45, 3.55, 2.5])

    add_image_if_exists(
        doc,
        ASSETS / "screenshot_dashboard_reference.png",
        "Gambar 1. Referensi rancangan dashboard utama sistem prediksi volume sampah.",
        width=6.25,
    )
    add_paragraph(
        doc,
        "Dashboard utama menempatkan ringkasan prediksi pada bagian atas agar pengguna "
        "dapat langsung mengetahui estimasi volume harian, mingguan, dan bulanan. Panel "
        "lain seperti grafik tren, faktor pengaruh, distribusi wilayah, performa model, "
        "dan riwayat prediksi digunakan untuk memperkuat analisis keputusan.",
    )
    add_image_if_exists(
        doc,
        ASSETS / "screenshot_prediksi_harian.png",
        "Gambar 2. Tampilan halaman prediksi harian dengan form input parameter.",
        width=6.25,
    )
    add_paragraph(
        doc,
        "Halaman prediksi harian digunakan untuk memasukkan parameter prediksi seperti "
        "tanggal, suhu, kelembaban, kepadatan penduduk, curah hujan, hari libur, akhir "
        "pekan, dan tingkat event. Warna komponen dibuat konsisten dengan tema hijau agar "
        "selaras dengan dashboard utama.",
    )
    add_image_if_exists(
        doc,
        ASSETS / "screenshot_history.png",
        "Gambar 3. Tampilan halaman data historis dan analisis dataset.",
        width=6.25,
    )
    add_paragraph(
        doc,
        "Halaman data historis menampilkan preview dataset, statistik deskriptif, serta "
        "grafik yang diberi nama agar pengguna memahami konteks visualisasi yang sedang "
        "dibaca.",
    )
    add_image_if_exists(
        doc,
        ASSETS / "screenshot_model.png",
        "Gambar 4. Tampilan halaman model dan performa sistem.",
        width=6.25,
    )
    add_paragraph(
        doc,
        "Halaman model dan performa berfungsi sebagai laporan evaluasi di dalam aplikasi. "
        "Pengguna dapat melihat model terbaik, ringkasan metrik, perbandingan model, "
        "serta grafik evaluasi yang membantu menjelaskan kualitas prediksi.",
    )

    add_subtitle(doc, "3.4 Gambar Grafik dan Penjelasan")
    add_image_if_exists(
        doc,
        REPORTS / "feature_importance.png",
        "Gambar 5. Grafik Feature Importance model terbaik.",
        width=5.8,
    )
    add_paragraph(
        doc,
        "Grafik feature importance menunjukkan bahwa event_level, holiday, dan weekend "
        "menjadi faktor yang paling berpengaruh terhadap volume sampah. Hal ini sejalan "
        "dengan kondisi nyata, karena aktivitas masyarakat pada event, hari libur, dan akhir "
        "pekan dapat meningkatkan atau mengubah pola timbulan sampah.",
    )
    add_image_if_exists(
        doc,
        REPORTS / "prediction_comparison.png",
        "Gambar 6. Grafik perbandingan volume aktual dan hasil prediksi.",
        width=6.2,
    )
    add_paragraph(
        doc,
        "Grafik aktual vs prediksi digunakan untuk melihat kedekatan garis hasil prediksi "
        "terhadap data sebenarnya. Semakin dekat pola prediksi dengan nilai aktual, semakin "
        "baik kemampuan model dalam membaca pola volume sampah.",
    )

    add_subtitle(doc, "3.5 Pengujian Sistem GUI")
    add_paragraph(
        doc,
        "Pengujian GUI dilakukan untuk memastikan setiap halaman dapat dibuka, komponen "
        "navigasi berjalan, tidak ada tampilan HTML mentah, dan gambar grafik model dapat "
        "muncul pada halaman yang sesuai.",
    )
    table = doc.add_table(rows=1, cols=4)
    table.rows[0].cells[0].text = "No"
    table.rows[0].cells[1].text = "Skenario"
    table.rows[0].cells[2].text = "Hasil yang Diharapkan"
    table.rows[0].cells[3].text = "Status"
    rows = [
        ("1", "Membuka halaman Dashboard", "Kartu ringkasan, grafik, dan panel faktor tampil tanpa error.", "Berhasil"),
        ("2", "Navigasi ke Prediksi Harian", "Form input tampil dengan warna yang sesuai tema aplikasi.", "Berhasil"),
        ("3", "Mengisi form prediksi", "Sistem menghasilkan nilai prediksi dan rekomendasi kebutuhan armada.", "Berhasil"),
        ("4", "Navigasi Prediksi Mingguan dan Bulanan", "Ringkasan prediksi periode tampil dan dapat dibaca.", "Berhasil"),
        ("5", "Membuka Data Historis", "Dataset, statistik, dan nama grafik analisis tampil jelas.", "Berhasil"),
        ("6", "Membuka Faktor Influensi", "Faktor pengaruh dan visualisasi ditampilkan sesuai tema.", "Berhasil"),
        ("7", "Membuka Model & Performa", "Tabel metrik, model terbaik, dan gambar grafik evaluasi tampil.", "Berhasil"),
        ("8", "Membuka Pengaturan", "Informasi sistem, latar belakang, solusi, dan manfaat tampil rapi.", "Berhasil"),
    ]
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].text = value
    style_table(table, [0.4, 2.25, 3.75, 1.1])

    add_paragraph(
        doc,
        "Selain pengujian manual, aplikasi juga dicek menggunakan kompilasi Python dan "
        "Streamlit AppTest. Hasil pengecekan menunjukkan setiap halaman utama dapat dirender "
        "tanpa exception, tidak ada blok kode HTML mentah yang muncul, dan gambar laporan "
        "model berhasil dibaca sebagai gambar.",
    )

    add_section_title(doc, "BAB IV HASIL DAN SIMPULAN")
    add_subtitle(doc, "4.1 Hasil Implementasi Sistem")
    add_paragraph(
        doc,
        "Hasil implementasi menunjukkan bahwa sistem prediksi volume sampah berhasil dibuat "
        "dalam bentuk aplikasi dashboard dan API. Pengguna dapat melihat ringkasan prediksi, "
        "menginput parameter prediksi harian, membaca grafik historis, melihat faktor yang "
        "memengaruhi volume sampah, dan memantau performa model.",
    )
    table = doc.add_table(rows=1, cols=5)
    table.rows[0].cells[0].text = "Model"
    table.rows[0].cells[1].text = "MAE"
    table.rows[0].cells[2].text = "RMSE"
    table.rows[0].cells[3].text = "R2 Score"
    table.rows[0].cells[4].text = "MAPE"
    rows = [
        ("Random Forest", "6,1334", "7,8186", "0,6406", "7,22%"),
        ("XGBoost", "5,9872", "7,5594", "0,6640", "7,05%"),
    ]
    for row in rows:
        cells = table.add_row().cells
        for idx, value in enumerate(row):
            cells[idx].text = value
    style_table(table, [1.75, 1.15, 1.15, 1.15, 1.15])
    add_paragraph(
        doc,
        "Berdasarkan tabel evaluasi, XGBoost dipilih sebagai model terbaik karena memiliki "
        "MAE, RMSE, dan MAPE yang lebih rendah dibanding Random Forest. Nilai R2 Score "
        "sebesar 0,6640 menunjukkan model mampu menjelaskan sekitar 66,40% variasi volume "
        "sampah pada data pengujian.",
    )

    add_subtitle(doc, "4.2 Simpulan")
    add_numbers(
        doc,
        [
            "Aplikasi Sistem Prediksi Volume Sampah berhasil dibuat menggunakan Python dengan dashboard Streamlit dan API FastAPI.",
            "Sistem dapat memprediksi volume sampah berdasarkan faktor cuaca, kalender, kepadatan penduduk, event, dan fitur waktu.",
            "Model XGBoost menjadi model terbaik dengan MAE 5,9872 ton, RMSE 7,5594 ton, R2 Score 0,6640, dan MAPE 7,05%.",
            "Dashboard membantu pengguna melihat prediksi, riwayat, faktor pengaruh, dan performa model secara lebih mudah.",
            "Sistem berpotensi membantu perencanaan pengangkutan sampah agar lebih efisien, adaptif, dan berbasis data.",
        ],
    )

    add_subtitle(doc, "4.3 Saran Pengembangan")
    add_bullets(
        doc,
        [
            "Menggunakan data operasional asli dari wilayah pelayanan agar model semakin sesuai dengan kondisi lapangan.",
            "Menambahkan fitur rute pengangkutan dan kapasitas truk untuk menghasilkan rekomendasi armada yang lebih detail.",
            "Membuat fitur login dan hak akses untuk pengguna admin, petugas, dan pimpinan.",
            "Menambahkan monitoring performa model secara berkala serta jadwal retraining otomatis.",
            "Mengintegrasikan sistem dengan sensor, laporan TPS, atau sistem informasi Dinas Lingkungan Hidup.",
        ],
    )

    add_section_title(doc, "LAMPIRAN")
    add_subtitle(doc, "A. Daftar Fitur Dataset")
    table = doc.add_table(rows=1, cols=2)
    table.rows[0].cells[0].text = "Fitur"
    table.rows[0].cells[1].text = "Keterangan"
    rows = [
        ("temperature", "Suhu harian dalam derajat Celsius."),
        ("rainfall", "Curah hujan harian dalam milimeter."),
        ("humidity", "Kelembaban udara dalam persen."),
        ("holiday", "Penanda hari libur, 1 untuk libur dan 0 untuk bukan libur."),
        ("weekend", "Penanda akhir pekan, 1 untuk akhir pekan dan 0 untuk hari kerja."),
        ("population_density", "Kepadatan penduduk dalam jiwa per kilometer persegi."),
        ("event_level", "Tingkat event atau kegiatan khusus pada skala 0 sampai 5."),
        ("waste_volume", "Target prediksi berupa volume sampah dalam ton."),
    ]
    for a, b in rows:
        cells = table.add_row().cells
        cells[0].text = a
        cells[1].text = b
    style_table(table, [2.0, 5.5])

    doc.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    path = build_doc()
    print(path)
