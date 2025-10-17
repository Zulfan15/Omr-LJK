# Smart OMR System

Sistem Optical Mark Recognition (OMR) untuk Lembar Jawaban Komputer berbasis Computer Vision dengan pipeline **Canny Edge → Threshold → Contour Sorting** sesuai penelitian JATISI 2021.

## 🎯 Fitur Utama

- **Template Processing**: Deteksi otomatis ROI dari template `Ljk_contoh.jpg`
- **Computer Vision Pipeline**: Implementasi algoritma Canny → Threshold → Contour Sorting
- **Accurate Detection**: Akurasi ≥ 97% dengan deteksi bubble berdasarkan fill-ratio
- **Flexible Configuration**: Jumlah soal fleksibel (40, 60, 100, dst) dari total 180 soal
- **Smart Analysis**: Deteksi jawaban ambigu, kosong, dan error secara otomatis
- **Export Results**: Export hasil ke Excel dengan rekap nilai dan persentase

## 🏗️ Arsitektur Sistem

```
smart-omr/
├── backend/                 # FastAPI Backend
│   ├── app.py              # Main FastAPI application
│   ├── requirements.txt    # Python dependencies
│   ├── omr/               # OMR Processing Modules
│   │   ├── preprocess.py       # Grayscale, Blur, Canny
│   │   ├── threshold_detect.py # Binary threshold
│   │   ├── contour_sorting.py  # FindContours + sort
│   │   ├── detect_answer.py    # Fill-ratio + pilihan
│   │   └── evaluate.py         # Bandingkan kunci & skor
│   └── data/exams/demo/   # Local JSON storage
│       ├── Ljk_contoh.jpg     # Template LJK
│       ├── exam_config.json   # Konfigurasi ujian
│       ├── answer_key.json    # Kunci jawaban
│       ├── roi_template.json  # ROI template data
│       └── results.jsonl      # Hasil penilaian
├── frontend/               # Next.js Frontend
│   ├── pages/             # Application pages
│   │   ├── index.tsx          # Dashboard
│   │   ├── config.tsx         # Pengaturan ujian
│   │   ├── answer-key.tsx     # Input kunci jawaban
│   │   ├── upload.tsx         # Upload & grading
│   │   └── results.tsx        # Hasil penilaian
│   └── components/        # Reusable components
│       ├── AnswerGrid.tsx     # Grid input kunci jawaban
│       ├── FileUpload.tsx     # Upload component
│       └── ResultTable.tsx    # Tabel hasil
└── README.md              # Dokumentasi
```

## 🚀 Cara Menjalankan

### Prerequisites

- Python 3.8+
- Node.js 16+
- npm atau yarn

### 1. Setup Backend

```bash
cd backend
pip install -r requirements.txt
python app.py
```

Backend akan berjalan di `http://localhost:8000`

### 2. Setup Frontend

```bash
cd frontend
npm install
npm run dev
```

Frontend akan berjalan di `http://localhost:3000`

### 3. Akses Aplikasi

Buka browser dan kunjungi `http://localhost:3000`

## 📖 Panduan Penggunaan

### 1. Konfigurasi Ujian
- Kunjungi halaman **Pengaturan Ujian**
- Isi judul ujian dan jumlah soal aktif (1-180)
- Tentukan sistem penilaian (skor benar/salah)
- Simpan konfigurasi

### 2. Input Kunci Jawaban
- Kunjungi halaman **Kunci Jawaban**
- Klik pilihan A-E untuk setiap soal
- Gunakan Quick Pattern untuk pengisian cepat
- Simpan kunci jawaban

### 3. Upload Template (Sekali)
- Kunjungi halaman **Upload LJK**
- Upload file `Ljk_contoh.jpg` sebagai template
- Sistem akan generate ROI secara otomatis

### 4. Process Lembar Jawaban Siswa
- Upload hasil scan lembar jawaban siswa
- Masukkan Student ID
- Klik "Process & Grade"
- Sistem akan memproses dengan pipeline OMR

### 5. Lihat Hasil
- Kunjungi halaman **Hasil Nilai**
- Lihat skor, persentase, dan detail per soal
- Export ke Excel untuk analisis

## 🔬 Pipeline OMR Processing

### 1. Pre-processing
```python
# Konversi ke grayscale
gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)

# Gaussian Blur
blurred = cv2.GaussianBlur(gray, (5, 5), 0)

# Canny Edge Detection
edges = cv2.Canny(blurred, 50, 150)
```

### 2. Threshold Detection
```python
# Adaptive Threshold
binary = cv2.adaptiveThreshold(
    image, 255, cv2.ADAPTIVE_THRESH_GAUSSIAN_C, 
    cv2.THRESH_BINARY_INV, 11, 2
)
```

### 3. Contour Sorting
```python
# Find contours
contours, _ = cv2.findContours(
    binary, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE
)

# Sort by position (top-to-bottom, left-to-right)
sorted_contours = sorted(contours, key=lambda c: (cy, cx))

# Group every 5 bubbles = 1 question (A-E)
```

### 4. Answer Detection
```python
# Calculate fill ratio
fill_ratio = filled_pixels / total_pixels

# Decision logic
if fill_ratio >= 0.6:     # Filled
    selected = True
elif fill_ratio < 0.45:   # Empty
    selected = False
else:                     # Ambiguous
    status = "ambiguous"
```

### 5. Evaluation
```python
# Compare with answer key
score = (correct_answers / total_questions) * 100

# Generate detailed results
result = {
    "score": score,
    "percentage": percentage,
    "items": question_details
}
```

## 📊 API Endpoints

| Endpoint | Method | Fungsi |
|----------|--------|--------|
| `/api/health` | GET | Health check |
| `/api/exams` | POST/GET | Konfigurasi ujian |
| `/api/answer-key` | POST/GET | Kunci jawaban |
| `/api/template` | POST | Upload template LJK |
| `/api/grade` | POST | Process & grade lembar jawaban |
| `/api/results` | GET | Ambil semua hasil |
| `/api/export` | GET | Export ke Excel |

## 🔧 Konfigurasi

### Format Template LJK
- File: `Ljk_contoh.jpg`
- Maksimal: 180 soal (36 baris × 5 pilihan)
- Layout: 2 kolom (1-90, 91-180)
- Pilihan: A, B, C, D, E

### Parameter Detection
```python
# Bubble detection
min_bubble_area = 50
max_bubble_area = 2000
filled_threshold = 0.6
empty_threshold = 0.45

# Canny edge
canny_lower = 50
canny_upper = 150
```

## 🎯 Hasil Contoh

### JSON Output
```json
{
  "student_id": "2023001",
  "score": 38.0,
  "percentage": 95.0,
  "total_questions": 40,
  "correct_answers": 38,
  "items": [
    {
      "question_number": 1,
      "student_answer": "B",
      "correct_answer": "B", 
      "correct": true,
      "status": "clear",
      "confidence": 0.95
    }
  ],
  "created_at": "2025-10-15T10:30:00"
}
```

## 📈 Akurasi & Performance

- **Target Akurasi**: ≥ 97% (sesuai penelitian JATISI)
- **Processing Time**: ~2-5 detik per lembar
- **Supported Formats**: JPG, PNG
- **Template Size**: Optimal 800-1200px width

## 🔍 Troubleshooting

### Error: Cannot detect bubbles
- Pastikan scan berkualitas tinggi (min 300 DPI)
- Hindari bayangan atau pencahayaan tidak merata
- Gunakan template `Ljk_contoh.jpg` yang tepat

### Error: Low confidence detection
- Periksa kualitas arsiran (tidak terlalu tipis/tebal)
- Pastikan tidak ada coretan di luar bubble
- Scan dengan kontras yang baik

### Error: API connection failed
- Pastikan backend berjalan di port 8000
- Check firewall/antivirus settings
- Restart kedua service (backend & frontend)

## 🤝 Kontribusi

1. Fork repository
2. Create feature branch
3. Commit changes
4. Push to branch
5. Create Pull Request

## 📄 Lisensi

MIT License - Lihat file LICENSE untuk detail.

## 📚 Referensi

- Penelitian JATISI 2021: "Deteksi Lembar Jawaban Komputer Menggunakan OMR di MTS Nurul Iman"
- OpenCV Documentation
- FastAPI Documentation
- Next.js Documentation

---

**Smart OMR System v1.0.0**  
Developed with ❤️ for educational institutions