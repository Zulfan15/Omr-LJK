# Panduan Troubleshooting - Smart OMR System

## 🎯 Masalah Umum dan Solusi

### 1. Kolom "JAWABAN SISWA" Kosong (Semua Nilai 0)

**Penyebab:**
- Threshold detection tidak akurat
- Bubble tidak terdeteksi
- ROI template salah
- Fill ratio calculation error

**Solusi yang Telah Diterapkan:**

#### A. Perbaikan Preprocessing
```python
# SEBELUM: Return Canny edges
edges = cv2.Canny(blurred, self.canny_lower, self.canny_upper)
return edges

# SEKARANG: Return grayscale + blur
blurred = cv2.GaussianBlur(gray, self.blur_kernel_size, 0)
return blurred
```

#### B. Perbaikan Threshold Parameters
```python
# Parameter disesuaikan untuk LJK OKSI 2025:
self.min_bubble_area = 30        # Lebih sensitif untuk bubble kecil
self.max_bubble_area = 500
self.filled_threshold = 0.35     # Threshold lebih rendah (lebih sensitif)
self.empty_threshold = 0.20
```

#### C. Perbaikan ROI Detection
```python
# Area jawaban disesuaikan:
answer_area_top = int(height * 0.50)      # 50% dari atas
answer_area_bottom = int(height * 0.98)   # 98% dari atas

# HoughCircles parameter:
minDist=15,      # Jarak minimum antar bubble
param2=15,       # Lebih sensitif
minRadius=5,     # Radius minimum
maxRadius=20     # Radius maximum
```

---

## 📋 Langkah Testing

### 1. Upload Template LJK
```
POST /api/template
- Upload: Ljk_contoh.jpg (template kosong)
- System akan generate ROI data
- Check log untuk jumlah bubble detected
```

### 2. Setup Exam Configuration
```
POST /api/exams
{
  "title": "Test Ujian",
  "total_questions": 40,
  "correct_score": 1.0,
  "wrong_score": 0.0
}
```

### 3. Input Answer Key
```
POST /api/answer-key
{
  "answers": {
    "1": "A",
    "2": "B",
    "3": "C",
    ...
  }
}
```

### 4. Upload & Grade Answer Sheet
```
POST /api/grade
- file: scanned_answer.jpg
- student_id: "12345"
```

---

## 🔍 Debug Output yang Harus Diperiksa

### Terminal Backend:
```
[TEMPLATE] Template saved to: ...
[TEMPLATE] ROI generated:
  - Template size: {'width': 1241, 'height': 1754}
  - Total bubbles detected: XXX
  - Estimated questions: XXX

[DEBUG] Preprocessed image shape: (1754, 1241)
[DEBUG] Binary image shape: (1754, 1241)
[DEBUG] Binary image white pixels: XXXXX
[DEBUG] Found XX question groups
[DEBUG] Detected answers for XX questions
[DEBUG] Q1: answer=A, status=clear, fill_ratios={'A': 0.65, 'B': 0.12, ...}
```

### Interpretasi Fill Ratios:
- **0.00 - 0.20**: Bubble kosong ✓
- **0.20 - 0.35**: Zone ambigu (batas)
- **0.35 - 1.00**: Bubble terisi ✓

### Status Detection:
- **clear**: 1 bubble terdeteksi terisi dengan jelas
- **empty**: Semua bubble kosong
- **ambiguous**: Multiple bubble terisi
- **error**: Error dalam detection

---

## 🛠️ Cara Menjalankan Test Script

1. **Simpan scan LJK siswa** ke:
   ```
   backend/data/exams/demo/test_scan.jpg
   ```

2. **Jalankan test script**:
   ```bash
   cd backend
   python test_detection.py
   ```

3. **Periksa output debug images**:
   - `debug_1_preprocessed.jpg` - Grayscale image setelah blur
   - `debug_2_binary.jpg` - Binary threshold result

4. **Analisis hasil**:
   - Cek jumlah question groups
   - Cek fill ratios untuk setiap bubble
   - Pastikan jawaban terdeteksi dengan benar

---

## ⚙️ Parameter Tuning

### Jika Terlalu Banyak False Positive (Semua bubble terdeteksi terisi):
```python
# Naikkan threshold
self.filled_threshold = 0.45  # Default: 0.35
```

### Jika Tidak Ada Bubble Terdeteksi:
```python
# Turunkan threshold
self.filled_threshold = 0.25  # Default: 0.35

# Perbesar area range
self.max_bubble_area = 800    # Default: 500
```

### Jika Contour Detection Gagal:
```python
# Adjust circularity tolerance
self.min_circularity = 0.2    # Default: 0.3

# Adjust aspect ratio
self.min_aspect_ratio = 0.3   # Default: 0.4
self.max_aspect_ratio = 3.0   # Default: 2.5
```

---

## 📝 Checklist Troubleshooting

- [ ] Template LJK sudah diupload dan ROI generated
- [ ] Exam configuration sudah disetting
- [ ] Answer key sudah diinput
- [ ] Scan LJK berkualitas baik (jelas, tidak blur, tidak terpotong)
- [ ] Backend running dan menampilkan debug log
- [ ] Fill ratios menunjukkan nilai yang reasonable (0-0.2 untuk kosong, >0.35 untuk terisi)
- [ ] Question groups terdeteksi sesuai jumlah soal
- [ ] Status detection menunjukkan "clear" untuk jawaban yang jelas

---

## 🎯 Expected Results

### Scan LJK Berkualitas Baik:
```
- Total bubbles detected: 900 (180 soal × 5 pilihan)
- Question groups found: 40 (untuk 40 soal aktif)
- Clear answers: >35 (>85% clear detection)
- Ambiguous answers: <5 (< 15%)
- Empty answers: 0 (jika semua soal dijawab)
```

### Detection Quality Score:
- **Excellent**: >90 (clear detection, no errors)
- **Good**: 70-90 (mostly clear, few ambiguous)
- **Fair**: 50-70 (some ambiguous, need review)
- **Poor**: <50 (many errors, need re-scan)

---

## 📞 Support

Jika masih mengalami masalah:
1. Jalankan test script dan simpan output
2. Check debug images
3. Periksa terminal backend untuk error messages
4. Adjust parameters sesuai dengan kondisi scan
