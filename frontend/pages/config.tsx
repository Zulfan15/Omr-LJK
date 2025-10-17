import React, { useState, useEffect } from 'react'
import Link from 'next/link'
import { toast } from 'react-hot-toast'
import { ArrowLeft, Save, Settings } from 'lucide-react'

interface ExamConfig {
  title: string
  total_questions: number
  correct_score: number
  wrong_score: number
  created_at?: string
}

export default function ConfigPage() {
  const [config, setConfig] = useState<ExamConfig>({
    title: '',
    total_questions: 40,
    correct_score: 1.0,
    wrong_score: 0.0
  })
  const [loading, setLoading] = useState(false)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    loadExistingConfig()
  }, [])

  const loadExistingConfig = async () => {
    setLoading(true)
    try {
      const response = await fetch('/api/exams')
      if (response.ok) {
        const data = await response.json()
        setConfig(data)
      }
    } catch (error) {
      console.log('No existing config found')
    } finally {
      setLoading(false)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()
    
    if (!config.title.trim()) {
      toast.error('Judul ujian harus diisi')
      return
    }

    if (config.total_questions < 1 || config.total_questions > 180) {
      toast.error('Jumlah soal harus antara 1-180')
      return
    }

    setSaving(true)
    try {
      const response = await fetch('/api/exams', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify(config)
      })

      if (response.ok) {
        toast.success('Konfigurasi ujian berhasil disimpan!')
      } else {
        const error = await response.json()
        toast.error(error.detail || 'Gagal menyimpan konfigurasi')
      }
    } catch (error) {
      toast.error('Error connecting to server')
    } finally {
      setSaving(false)
    }
  }

  const handleInputChange = (field: keyof ExamConfig, value: string | number) => {
    setConfig(prev => ({
      ...prev,
      [field]: value
    }))
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-4xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <Link href="/" className="inline-flex items-center text-blue-600 hover:text-blue-800 mb-4">
            <ArrowLeft className="h-5 w-5 mr-2" />
            Kembali ke Dashboard
          </Link>
          
          <div className="flex items-center space-x-3">
            <Settings className="h-8 w-8 text-blue-600" />
            <div>
              <h1 className="text-3xl font-bold text-gray-900">Pengaturan Ujian</h1>
              <p className="text-gray-600">Konfigurasi parameter ujian dan penilaian</p>
            </div>
          </div>
        </div>

        {/* Configuration Form */}
        <div className="card">
          <div className="card-header">
            <h2 className="text-xl font-semibold text-gray-900">Konfigurasi Ujian</h2>
          </div>
          
          <div className="card-body">
            <form onSubmit={handleSubmit} className="space-y-6">
              {/* Exam Title */}
              <div>
                <label className="form-label">
                  Judul Ujian *
                </label>
                <input
                  type="text"
                  className="form-input"
                  value={config.title}
                  onChange={(e) => handleInputChange('title', e.target.value)}
                  placeholder="Contoh: Ujian Tengah Semester Matematika"
                  required
                />
                <p className="text-sm text-gray-500 mt-1">
                  Nama ujian yang akan ditampilkan dalam hasil
                </p>
              </div>

              {/* Total Questions */}
              <div>
                <label className="form-label">
                  Jumlah Soal Aktif *
                </label>
                <input
                  type="number"
                  className="form-input"
                  value={config.total_questions}
                  onChange={(e) => handleInputChange('total_questions', parseInt(e.target.value) || 0)}
                  min="1"
                  max="180"
                  required
                />
                <p className="text-sm text-gray-500 mt-1">
                  Jumlah soal yang akan dinilai (maksimal 180 soal dari template)
                </p>
              </div>

              {/* Scoring System */}
              <div className="grid grid-cols-1 md:grid-cols-2 gap-6">
                <div>
                  <label className="form-label">
                    Skor Jawaban Benar
                  </label>
                  <input
                    type="number"
                    step="0.1"
                    className="form-input"
                    value={config.correct_score}
                    onChange={(e) => handleInputChange('correct_score', parseFloat(e.target.value) || 0)}
                    min="0"
                  />
                  <p className="text-sm text-gray-500 mt-1">
                    Poin yang diberikan untuk jawaban benar
                  </p>
                </div>

                <div>
                  <label className="form-label">
                    Skor Jawaban Salah
                  </label>
                  <input
                    type="number"
                    step="0.1"
                    className="form-input"
                    value={config.wrong_score}
                    onChange={(e) => handleInputChange('wrong_score', parseFloat(e.target.value) || 0)}
                  />
                  <p className="text-sm text-gray-500 mt-1">
                    Poin yang diberikan untuk jawaban salah (bisa negatif)
                  </p>
                </div>
              </div>

              {/* Preview */}
              <div className="bg-gray-50 p-4 rounded-lg">
                <h3 className="font-semibold text-gray-900 mb-2">Preview Penilaian</h3>
                <div className="text-sm text-gray-600 space-y-1">
                  <p>
                    <span className="font-medium">Skor Maksimal:</span> {' '}
                    {(config.total_questions * config.correct_score).toFixed(1)} poin
                  </p>
                  <p>
                    <span className="font-medium">Contoh Perhitungan:</span> {' '}
                    Jika benar {Math.ceil(config.total_questions * 0.8)} soal = {' '}
                    {(Math.ceil(config.total_questions * 0.8) * config.correct_score).toFixed(1)} poin {' '}
                    ({((Math.ceil(config.total_questions * 0.8) * config.correct_score) / (config.total_questions * config.correct_score) * 100).toFixed(1)}%)
                  </p>
                </div>
              </div>

              {/* Submit Button */}
              <div className="flex justify-end space-x-4">
                <Link href="/" className="btn-secondary">
                  Batal
                </Link>
                <button
                  type="submit"
                  disabled={saving}
                  className="btn-primary flex items-center space-x-2"
                >
                  {saving ? (
                    <>
                      <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                      <span>Menyimpan...</span>
                    </>
                  ) : (
                    <>
                      <Save className="h-4 w-4" />
                      <span>Simpan Konfigurasi</span>
                    </>
                  )}
                </button>
              </div>
            </form>
          </div>
        </div>

        {/* Information */}
        <div className="mt-8 bg-blue-50 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-blue-900 mb-4">
            Informasi Template LJK
          </h3>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-6 text-blue-800">
            <div>
              <h4 className="font-medium mb-2">Spesifikasi Template:</h4>
              <ul className="text-sm space-y-1">
                <li>• Template: Ljk_contoh.jpg</li>
                <li>• Maksimal 180 soal (36 baris × 5 pilihan)</li>
                <li>• Pilihan: A, B, C, D, E</li>
                <li>• Layout: 2 kolom (1-90, 91-180)</li>
              </ul>
            </div>
            <div>
              <h4 className="font-medium mb-2">Pipeline Processing:</h4>
              <ul className="text-sm space-y-1">
                <li>• Canny Edge Detection</li>
                <li>• Adaptive Threshold</li>
                <li>• Contour Sorting</li>
                <li>• Fill-ratio Analysis (≥60% = terisi)</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}