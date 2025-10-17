# 🔧 Diagnosis dan Solusi - Smart OMR System

## ❌ Masalah yang Terdeteksi:

Dari log Anda:
```
[DEBUG] Binary image white pixels: 457962
[DEBUG] Found 4 question groups (Expected: 40)
[DEBUG] Q1: fill_ratios={'A': 1.0, 'B': 1.0, ...}  ← SEMUA BUBBLE TERDETEKSI PENUH!
```

**Root Cause**: Binary threshold menghasilkan terlalu banyak white pixels (21% dari total), menyebabkan:
1. Semua bubble dianggap "terisi" (fill_ratio 0.8-1.0)
2. Hanya 4 question groups terdeteksi (seharusnya 40)
3. Semua jawaban "ambiguous" karena semua bubble terisi

---

## ✅ Perbaikan yang Telah Diterapkan:

### 1. **Enhanced Auto Threshold**
- Deteksi otomatis jika white ratio > 30%
- Mencoba multiple threshold methods
- Adjustable parameters berdasarkan hasil

### 2. **Debug Image Saving**
System sekarang otomatis save debug images ke:
```
backend/data/exams/demo/debug/
  - {student_id}_1_preprocessed.jpg  ← Grayscale + blur
  - {student_id}_2_binary.jpg        ← Binary threshold result
```

### 3. **Enhanced Logging**
```
[THRESHOLD] Image stats: mean=X, std=Y
[THRESHOLD] Otsu white ratio: X%
[DEBUG] Binary pixels - White: X (Y%), Black: X (Y%)
[WARNING] White pixel ratio too high!
```

---

## 🧪 TESTING SEKARANG:

### **Langkah 1: Upload & Grade LJK**
1. Buka http://localhost:3000/upload
2. Upload LJK yang sudah diisi
3. Perhatikan **terminal backend** untuk log detail

### **Langkah 2: Periksa Debug Images**
Buka folder: `backend/data/exams/demo/debug/`

Lihat file:
- `{student_id}_1_preprocessed.jpg` - Harus grayscale clear
- `{student_id}_2_binary.jpg` - Harus:
  - **Background: HITAM (0)**
  - **Filled bubbles: PUTIH (255)**
  - **Empty bubbles: HITAM (0)**

### **Langkah 3: Analisis Log**
Cari di terminal:
```
[THRESHOLD] Otsu white ratio: X%
```

**Expected values:**
- ✅ **Good**: 5-15% white (hanya filled bubbles)
- ⚠️ **Warning**: 15-25% white (banyak noise)
- ❌ **Bad**: >25% white (threshold salah!)

---

## 🔧 Manual Fix Jika Masih Bermasalah:

### **Jika White Ratio Masih Terlalu Tinggi:**

Edit `backend/omr/threshold_detect.py`:

```python
def auto_threshold(self, image: np.ndarray):
    # ... existing code ...
    
    # TAMBAHKAN INI untuk force higher threshold:
    if white_ratio_otsu > 0.25:
        # Gunakan threshold lebih tinggi
        self.threshold_value = 200  # Increase dari 180
        binary = self._simple_threshold(image)
```

### **Jika Perlu Invert Binary Image:**

Jika debug image menunjukkan terbalik, edit `backend/app.py`:

```python
# Setelah line: binary_img = threshold_detector.apply_threshold(...)
# TAMBAHKAN:
if white_ratio > 0.30:
    print("[FIX] Inverting binary image...")
    binary_img = cv2.bitwise_not(binary_img)
```

---

## 📊 Expected Results (Target):

```
[THRESHOLD] Otsu white ratio: 8-12%
[DEBUG] Binary pixels - White: ~150000 (8%), Black: ~2000000 (92%)
[DEBUG] Found 38-42 question groups
[DEBUG] Q1: answer=A, status=clear, fill_ratios={
    'A': 0.67,  ← Filled
    'B': 0.08,  ← Empty
    'C': 0.09,  ← Empty
    'D': 0.11,  ← Empty
    'E': 0.07   ← Empty
}
```

---

## 🎯 Action Items:

1. ✅ Backend sudah running dengan perubahan baru
2. ⏭️ Upload LJK dan perhatikan terminal log
3. ⏭️ Check debug images di folder `debug/`
4. ⏭️ Screenshot dan share hasil log jika masih bermasalah

---

## 📝 Notes:

- Template detection sudah **BAGUS** (898 bubbles detected)
- Masalah ada di **threshold detection** saat grading
- Debug images akan sangat membantu diagnosis
- White pixel ratio adalah kunci - harus <20%

**Silakan upload LJK dan lihat hasilnya!** 🚀
