# Analisis OpenCV LJK Checker.ipynb

## Overview
Notebook `OpenCV LJK Checker.ipynb` **berhasil mendeteksi jawaban dengan akurat**. Setelah analisis mendalam, ditemukan beberapa perbedaan kunci dengan implementasi sebelumnya.

---

## Perbedaan Kunci yang Menyebabkan Keberhasilan

### 1. **Threshold Approach yang Berbeda**

#### ❌ Pendekatan Lama (GAGAL)
```python
# Menggunakan THRESH_BINARY_INV
_, binary = cv2.threshold(gray, 180, 255, cv2.THRESH_BINARY_INV)
# Hasil: white = filled bubble, black = background
```

#### ✅ Pendekatan Notebook (BERHASIL)
```python
# Menggunakan THRESH_BINARY biasa dengan threshold 220
__, binary = cv2.threshold(gray, 220, 255, cv2.THRESH_BINARY)
# Hasil: white = background, black = filled bubble
```

**Kenapa Berbeda?**
- **THRESH_BINARY**: Pixel > 220 → white (255), pixel ≤ 220 → black (0)
- Scan LJK yang sangat terang (mean=233) menghasilkan mostly white background
- Filled bubbles (lebih gelap) → black pixels
- Empty bubbles (sama terang dengan background) → white pixels

---

### 2. **Morphological Operations yang Lebih Agresif**

Notebook melakukan **3 tahap cleanup** untuk menghilangkan noise:

```python
# 1. DILATE (5×4 kernel) - perlebar bubble agar lebih jelas
kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 4))
morph = cv2.dilate(binary_inv, kernel, iterations=1)

# 2. ERODE horizontal (14×2 kernel) - bersihkan noise horizontal
kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (14, 2))
morph = cv2.erode(morph, kernel, iterations=1)

# 3. ERODE vertical (1×4 kernel) - bersihkan noise vertikal
kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 4))
morph = cv2.erode(morph, kernel, iterations=1)
```

**Efek:**
- Menghilangkan garis-garis dan noise kecil
- Membuat bubble shape lebih konsisten
- Meningkatkan akurasi contour detection

---

### 3. **Hough Circle Transform untuk Deteksi Bubble**

Notebook menggunakan **cv2.HoughCircles** untuk deteksi yang lebih robust:

```python
circles = cv2.HoughCircles(
    img, 
    cv2.HOUGH_GRADIENT, 
    1,
    minDist=img.shape[0]/64,  # Jarak minimum antar circle
    param1=200,                # Canny edge threshold
    param2=11,                 # Accumulator threshold
    minRadius=6,               # Radius minimum bubble
    maxRadius=10               # Radius maximum bubble
)
```

**Keuntungan:**
- Lebih spesifik untuk bentuk lingkaran sempurna
- Mengurangi false positive dari shape non-circular
- Lebih toleran terhadap variasi ukuran bubble

---

### 4. **Fill Ratio Detection yang Terbalik**

#### ❌ Logika Lama (SALAH)
```python
# Binary: white = filled, black = bg
filled_pixels = np.sum(masked_roi == 255)  # Hitung white pixels
fill_ratio = filled_pixels / total_pixels
# filled_threshold = 0.35 (jika white pixels > 35% = terisi)
```

#### ✅ Logika Notebook (BENAR)
```python
# Binary: white = bg, black = filled
white_pixels = cv2.countNonZero(bubble_roi)
# Jika white_pixels <= 0.55 * area → bubble TERISI
# Artinya: jika black_pixels >= 0.45 * area → bubble TERISI
```

**Perbedaan Fundamental:**
- Notebook: **BLACK pixels = filled bubble**
- Lama: **WHITE pixels = filled bubble**
- Ini inversi total!

---

## Implementasi Baru

Berdasarkan analisis notebook, sistem Smart OMR telah diupdate dengan pendekatan baru:

### File yang Dimodifikasi:

#### 1. `backend/omr/threshold_detect.py`
```python
def auto_threshold(self, image: np.ndarray):
    # Gunakan THRESH_BINARY (bukan INV) dengan threshold 220
    _, binary = cv2.threshold(image, 220, 255, cv2.THRESH_BINARY)
    
    # Invert untuk morphology processing
    binary_inv = cv2.bitwise_not(binary)
    
    # 3-stage morphological operations
    # 1. Dilate (5×4)
    kernel_dilate = cv2.getStructuringElement(cv2.MORPH_RECT, (5, 4))
    morph = cv2.dilate(binary_inv, kernel_dilate, iterations=1)
    
    # 2. Erode horizontal (14×2)
    kernel_erode_h = cv2.getStructuringElement(cv2.MORPH_RECT, (14, 2))
    morph = cv2.erode(morph, kernel_erode_h, iterations=1)
    
    # 3. Erode vertical (1×4)
    kernel_erode_v = cv2.getStructuringElement(cv2.MORPH_RECT, (1, 4))
    morph = cv2.erode(morph, kernel_erode_v, iterations=1)
    
    # Invert kembali: white bg, black bubbles
    binary_clean = cv2.bitwise_not(morph)
    
    return binary_clean
```

#### 2. `backend/omr/detect_answer.py`
```python
class AnswerDetector:
    def __init__(self):
        # BLACK pixels = filled bubble (mengikuti notebook)
        self.filled_threshold = 0.45    # 45% black = terisi
        self.empty_threshold = 0.20     # < 20% black = kosong

def _calculate_fill_ratio(self, binary_image, bubble_data):
    # Hitung BLACK pixels (bukan white!)
    white_pixels = np.sum(masked_roi == 255)
    black_pixels = total_pixels - white_pixels
    
    fill_ratio = black_pixels / total_pixels  # INVERTED!
    
    return fill_ratio, black_pixels, total_pixels
```

---

## Expected Results

Dengan pendekatan baru ini, sistem seharusnya:

### ✅ Binary Image Quality
```
[THRESHOLD] Black ratio: 10-20% (bubbles + text)
[THRESHOLD] White ratio: 80-90% (background)
```

### ✅ Contour Detection
```
[CONTOUR] Filtered bubble contours: ~900 (untuk 180 soal × 5 pilihan)
[CONTOUR] Grouped into ~40 question groups (per section)
```

### ✅ Fill Ratio Detection
```
Empty bubble:  fill_ratio = 0.05-0.15 (5-15% black pixels)
Filled bubble: fill_ratio = 0.50-0.80 (50-80% black pixels)
```

### ✅ Grading Accuracy
```
Expected: 40/40 questions detected
Expected: Correct answers match with answer key
Expected: Score calculation accurate
```

---

## Testing Instructions

1. **Upload Template LJK** ke halaman Upload
   - Pastikan ~898 bubbles terdeteksi
   - Check debug image `*_2_binary.jpg` → harus terlihat white background, dark bubbles

2. **Upload Student Answer Sheet**
   - Check log output:
     ```
     [THRESHOLD] Black ratio: ~15% ✅
     [CONTOUR] Filtered bubble contours: ~900 ✅
     [CONTOUR] Grouped into 40 question groups ✅
     ```

3. **Verify Fill Ratios**
   - Empty bubbles: 0.05-0.20
   - Filled bubbles: 0.45-0.80
   - NOT all 0.0 or all 1.0

4. **Check Grading Results**
   - Questions detected: 40/40
   - Correct answers counted properly
   - Score calculation accurate

---

## Technical Insights

### Mengapa Notebook Berhasil?

1. **Threshold 220 Optimal untuk Scan Terang**
   - Mean intensity = 233 → background sangat terang
   - Threshold 220 memisahkan filled bubbles (darker) dari background
   - THRESH_BINARY menghasilkan interpretasi yang benar

2. **Morphological Cleanup Essential**
   - LJK memiliki banyak noise: garis tabel, text, border
   - 3-stage morphology menghapus noise tanpa merusak bubble
   - Bubble shape menjadi lebih uniform untuk contour detection

3. **Black = Filled adalah Natural**
   - Filled bubble = pensil/pen marks = dark on paper
   - Scan menghasilkan dark area = low pixel values
   - THRESH_BINARY naturally maps dark → black (0)
   - Lebih intuitif dan konsisten dengan realitas fisik

---

## Next Steps

Jika masih ada masalah:

1. **Check Debug Images** di `data/exams/demo/debug/`
   - `*_1_preprocessed.jpg` → grayscale clear?
   - `*_2_binary.jpg` → white bg, dark bubbles?
   - `*_3_contours.jpg` → bubbles outlined correctly?

2. **Analyze Log Output**
   - Black ratio ~10-20%?
   - Contour count ~900?
   - Fill ratios realistic (not all 0 or all 1)?

3. **Fine-tune Parameters** jika diperlukan:
   - Threshold value (currently 220)
   - Morphology kernel sizes
   - Filled threshold (currently 0.45)
   - Bubble area ranges

---

## Conclusion

Notebook **OpenCV LJK Checker.ipynb** menggunakan pendekatan yang **fundamentally berbeda** dalam interpretasi binary image dan fill ratio. Dengan mengadopsi pendekatan ini, Smart OMR seharusnya sekarang bisa mendeteksi jawaban dengan akurat seperti notebook.

**Kunci Sukses:**
- ✅ THRESH_BINARY (bukan INV) dengan threshold 220
- ✅ 3-stage morphological cleanup
- ✅ BLACK pixels = filled bubbles (logika terbalik)
- ✅ Fill threshold 45% untuk black pixels

**Silakan upload LJK lagi untuk testing! 🎯**
