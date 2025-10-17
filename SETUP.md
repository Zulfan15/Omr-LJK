# 🚀 Instruksi Menjalankan Smart OMR System

## 📋 Prerequisites

Pastikan sudah terinstall:
- **Python 3.8+** ([Download Python](https://python.org/downloads/))
- **Node.js 16+** ([Download Node.js](https://nodejs.org/))
- **Git** (opsional, untuk clone repository)

## 🔧 Setup dan Instalasi

### 1. Persiapan Environment

```bash
# Clone atau download project
cd smart-omr/

# Atau jika download ZIP, extract ke folder smart-omr/
```

### 2. Setup Backend (FastAPI)

```bash
# Masuk ke folder backend
cd backend/

# Install dependencies Python
pip install -r requirements.txt

# Atau gunakan virtual environment (recommended)
python -m venv venv

# Aktivasi virtual environment
# Windows:
venv\Scripts\activate
# Linux/Mac:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 3. Setup Frontend (Next.js)

```bash
# Buka terminal baru, masuk ke folder frontend
cd frontend/

# Install dependencies Node.js
npm install

# Atau gunakan yarn
yarn install
```

## ▶️ Menjalankan Aplikasi

### 1. Jalankan Backend Server

```bash
# Di folder backend/
python app.py
```

✅ **Backend berhasil jika muncul:**
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started reloader process
INFO:     Started server process
```

### 2. Jalankan Frontend Server

```bash
# Di terminal baru, folder frontend/
npm run dev

# Atau dengan yarn
yarn dev
```

✅ **Frontend berhasil jika muncul:**
```
ready - started server on 0.0.0.0:3000, url: http://localhost:3000
```

### 3. Akses Aplikasi

Buka browser dan kunjungi: **http://localhost:3000**

## 🔄 Workflow Penggunaan

### Step 1: Konfigurasi Ujian
1. Klik **"Pengaturan Ujian"**
2. Isi:
   - Judul ujian: `Ujian Matematika Kelas 12`
   - Jumlah soal aktif: `40` (atau sesuai kebutuhan)
   - Skor benar: `1.0`
   - Skor salah: `0.0`
3. Klik **"Simpan Konfigurasi"**

### Step 2: Input Kunci Jawaban
1. Klik **"Kunci Jawaban"**
2. Klik pilihan A/B/C/D/E untuk setiap soal
3. Gunakan **Quick Pattern** untuk mengisi cepat:
   - "Semua A" = semua jawaban A
   - "A-B-C-D-E" = pola berulang A,B,C,D,E
4. Klik **"Simpan Kunci Jawaban"**

### Step 3: Upload Template (Sekali saja)
1. Klik **"Upload LJK"**
2. Tab **"Upload Template"**
3. Upload file `Ljk_contoh.jpg`
4. Sistem generate ROI otomatis

### Step 4: Process Lembar Jawaban Siswa
1. Tab **"Grade Student Sheet"**
2. Upload scan lembar jawaban siswa (.jpg/.png)
3. Masukkan Student ID: `2023001`
4. Klik **"Process & Grade"**
5. Tunggu hasil processing (2-5 detik)

### Step 5: Lihat Hasil
1. Klik **"Hasil Nilai"**
2. Lihat tabel hasil dengan:
   - Student ID
   - Score & Percentage
   - Detail jawaban per soal
3. Klik **"Export Excel"** untuk download

## 🛠️ Troubleshooting

### Error: "Cannot connect to backend server"
**Solusi:**
```bash
# Pastikan backend berjalan di port 8000
cd backend/
python app.py

# Check di browser: http://localhost:8000/api/health
# Harus menampilkan: {"status":"healthy","message":"Smart OMR System is running"}
```

### Error: "Module not found" (Python)
**Solusi:**
```bash
# Install ulang dependencies
cd backend/
pip install --upgrade pip
pip install -r requirements.txt

# Atau gunakan virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

### Error: "Cannot find module" (Node.js)
**Solusi:**
```bash
# Install ulang dependencies
cd frontend/
rm -rf node_modules package-lock.json  # Linux/Mac
# Atau hapus manual folder node_modules dan file package-lock.json

npm install
# Atau
yarn install
```

### Error: "Port already in use"
**Solusi:**
```bash
# Backend (port 8000)
# Windows:
netstat -ano | findstr :8000
taskkill /PID <PID_NUMBER> /F

# Linux/Mac:
lsof -ti:8000
kill -9 <PID_NUMBER>

# Frontend (port 3000)
# Matikan proses npm/yarn, lalu jalankan ulang
```

### Error: "Cannot detect bubbles"
**Solusi:**
- Gunakan scan berkualitas tinggi (min 300 DPI)
- Pastikan tidak ada bayangan pada scan
- Template harus file `Ljk_contoh.jpg` yang benar
- Arsiran bubble harus jelas (tidak terlalu tipis)

## 📊 Testing dengan Data Demo

Sistem sudah include data demo:
- **Exam Config**: 40 soal, Ujian Matematika
- **Answer Key**: Pattern A-B-C-D-E berulang
- **Template ROI**: Sudah dikonfigurasi untuk Ljk_contoh.jpg

Untuk testing cepat:
1. Langsung ke **Upload LJK**
2. Upload lembar jawaban siswa
3. Masukkan Student ID: `TEST001`
4. Klik Process & Grade

## 🎯 Hasil Yang Diharapkan

### Console Output Backend:
```
INFO:     Started server process [12345]
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://0.0.0.0:8000
```

### Console Output Frontend:
```
ready - started server on 0.0.0.0:3000
info  - Loaded env from .env.local
```

### Hasil JSON Processing:
```json
{
  "student_id": "2023001",
  "score": 38.0,
  "percentage": 95.0,
  "total_questions": 40,
  "correct_answers": 38,
  "wrong_answers": 2,
  "empty_answers": 0,
  "items": [...]
}
```

## 🔄 Development Mode vs Production

### Development (saat ini):
- Backend: http://localhost:8000
- Frontend: http://localhost:3000
- Hot reload aktif
- Debug mode ON

### Production (deploy):
```bash
# Frontend build
cd frontend/
npm run build
npm run start

# Backend production
cd backend/
pip install gunicorn
gunicorn app:app -w 4 -k uvicorn.workers.UvicornWorker
```

## 📞 Support

Jika masih ada kendala:
1. Pastikan Python & Node.js versi terbaru
2. Restart komputer jika perlu
3. Check firewall/antivirus settings
4. Gunakan terminal/command prompt sebagai Administrator

---

**🎉 Selamat! Smart OMR System siap digunakan!**

Kunjungi http://localhost:3000 dan mulai grade lembar jawaban dengan akurasi tinggi menggunakan Computer Vision pipeline yang canggih.