import React, { useState, useEffect } from 'react'
import Link from 'next/link'
import { toast } from 'react-hot-toast'
import { ArrowLeft, Save, Key, Download, Upload } from 'lucide-react'
import AnswerGrid from '../components/AnswerGrid'

interface ExamConfig {
  title: string
  total_questions: number
  correct_score: number
  wrong_score: number
}

interface AnswerKey {
  answers: { [key: number]: string }
  created_at?: string
}

export default function AnswerKeyPage() {
  const [examConfig, setExamConfig] = useState<ExamConfig | null>(null)
  const [answers, setAnswers] = useState<{ [key: number]: string }>({})
  const [loading, setLoading] = useState(true)
  const [saving, setSaving] = useState(false)

  useEffect(() => {
    loadData()
  }, [])

  const loadData = async () => {
    setLoading(true)
    try {
      // Load exam config
      const configResponse = await fetch('/api/exams')
      if (configResponse.ok) {
        const config = await configResponse.json()
        setExamConfig(config)
        
        // Load existing answer key
        try {
          const keyResponse = await fetch('/api/answer-key')
          if (keyResponse.ok) {
            const keyData = await keyResponse.json()
            setAnswers(keyData.answers || {})
          }
        } catch (error) {
          console.log('No existing answer key found')
        }
      } else {
        toast.error('Konfigurasi ujian belum dibuat. Silakan buat konfigurasi terlebih dahulu.')
      }
    } catch (error) {
      toast.error('Error loading data')
    } finally {
      setLoading(false)
    }
  }

  const handleAnswerChange = (questionNumber: number, answer: string) => {
    setAnswers(prev => {
      const newAnswers = { ...prev }
      if (answer === '') {
        delete newAnswers[questionNumber]
      } else {
        newAnswers[questionNumber] = answer
      }
      return newAnswers
    })
  }

  const handleSave = async () => {
    if (!examConfig) {
      toast.error('Konfigurasi ujian tidak ditemukan')
      return
    }

    const filledAnswers = Object.keys(answers).filter(q => answers[parseInt(q)]).length
    if (filledAnswers === 0) {
      toast.error('Minimal satu jawaban harus diisi')
      return
    }

    setSaving(true)
    try {
      const response = await fetch('/api/answer-key', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json'
        },
        body: JSON.stringify({ answers })
      })

      if (response.ok) {
        toast.success(`Kunci jawaban berhasil disimpan! (${filledAnswers}/${examConfig.total_questions} soal)`)
      } else {
        const error = await response.json()
        toast.error(error.detail || 'Gagal menyimpan kunci jawaban')
      }
    } catch (error) {
      toast.error('Error connecting to server')
    } finally {
      setSaving(false)
    }
  }

  const handleClearAll = () => {
    if (confirm('Apakah Anda yakin ingin menghapus semua jawaban?')) {
      setAnswers({})
      toast.success('Semua jawaban telah dihapus')
    }
  }

  const handleGeneratePattern = (pattern: 'A' | 'B' | 'C' | 'D' | 'E' | 'alternating') => {
    if (!examConfig) return

    const newAnswers: { [key: number]: string } = {}
    
    if (pattern === 'alternating') {
      const options = ['A', 'B', 'C', 'D', 'E']
      for (let i = 1; i <= examConfig.total_questions; i++) {
        newAnswers[i] = options[(i - 1) % 5]
      }
    } else {
      for (let i = 1; i <= examConfig.total_questions; i++) {
        newAnswers[i] = pattern
      }
    }
    
    setAnswers(newAnswers)
    toast.success(`Pattern ${pattern} telah diterapkan`)
  }

  const getCompletionStats = () => {
    if (!examConfig) return { filled: 0, total: 0, percentage: 0 }
    
    const filled = Object.keys(answers).filter(q => answers[parseInt(q)]).length
    const total = examConfig.total_questions
    const percentage = total > 0 ? (filled / total) * 100 : 0
    
    return { filled, total, percentage }
  }

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-blue-600"></div>
      </div>
    )
  }

  if (!examConfig) {
    return (
      <div className="min-h-screen bg-gray-50 flex items-center justify-center">
        <div className="text-center">
          <div className="text-6xl mb-4">⚠️</div>
          <h2 className="text-2xl font-bold text-gray-900 mb-4">
            Konfigurasi Ujian Belum Dibuat
          </h2>
          <p className="text-gray-600 mb-6">
            Silakan buat konfigurasi ujian terlebih dahulu sebelum mengisi kunci jawaban.
          </p>
          <Link href="/config" className="btn-primary">
            Buat Konfigurasi Ujian
          </Link>
        </div>
      </div>
    )
  }

  const stats = getCompletionStats()

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-6xl mx-auto px-4 sm:px-6 lg:px-8 py-8">
        {/* Header */}
        <div className="mb-8">
          <Link href="/" className="inline-flex items-center text-blue-600 hover:text-blue-800 mb-4">
            <ArrowLeft className="h-5 w-5 mr-2" />
            Kembali ke Dashboard
          </Link>
          
          <div className="flex items-center justify-between">
            <div className="flex items-center space-x-3">
              <Key className="h-8 w-8 text-green-600" />
              <div>
                <h1 className="text-3xl font-bold text-gray-900">Kunci Jawaban</h1>
                <p className="text-gray-600">{examConfig.title}</p>
              </div>
            </div>
            
            {/* Stats */}
            <div className="text-right">
              <div className="text-2xl font-bold text-green-600">
                {stats.filled}/{stats.total}
              </div>
              <div className="text-sm text-gray-500">
                {stats.percentage.toFixed(1)}% selesai
              </div>
            </div>
          </div>
        </div>

        {/* Action Buttons */}
        <div className="mb-6 flex flex-wrap items-center justify-between gap-4">
          <div className="flex flex-wrap items-center gap-2">
            <span className="text-sm font-medium text-gray-700">Quick Pattern:</span>
            {['A', 'B', 'C', 'D', 'E'].map(option => (
              <button
                key={option}
                onClick={() => handleGeneratePattern(option as any)}
                className="px-3 py-1 text-xs bg-gray-100 hover:bg-gray-200 rounded border"
              >
                Semua {option}
              </button>
            ))}
            <button
              onClick={() => handleGeneratePattern('alternating')}
              className="px-3 py-1 text-xs bg-blue-100 hover:bg-blue-200 text-blue-700 rounded border border-blue-300"
            >
              A-B-C-D-E
            </button>
            <button
              onClick={handleClearAll}
              className="px-3 py-1 text-xs bg-red-100 hover:bg-red-200 text-red-700 rounded border border-red-300"
            >
              Clear All
            </button>
          </div>
          
          <div className="flex items-center space-x-2">
            <button
              onClick={handleSave}
              disabled={saving || stats.filled === 0}
              className="btn-success flex items-center space-x-2"
            >
              {saving ? (
                <>
                  <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-white"></div>
                  <span>Menyimpan...</span>
                </>
              ) : (
                <>
                  <Save className="h-4 w-4" />
                  <span>Simpan Kunci Jawaban</span>
                </>
              )}
            </button>
          </div>
        </div>

        {/* Progress Bar */}
        <div className="mb-6">
          <div className="flex items-center justify-between text-sm text-gray-600 mb-2">
            <span>Progress pengisian</span>
            <span>{stats.percentage.toFixed(1)}%</span>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-2">
            <div 
              className="bg-green-500 h-2 rounded-full transition-all duration-300"
              style={{ width: `${stats.percentage}%` }}
            ></div>
          </div>
        </div>

        {/* Answer Grid */}
        <AnswerGrid
          totalQuestions={examConfig.total_questions}
          answers={answers}
          onAnswerChange={handleAnswerChange}
          disabled={saving}
        />

        {/* Information */}
        <div className="mt-8 grid grid-cols-1 md:grid-cols-2 gap-6">
          <div className="bg-blue-50 rounded-lg p-6">
            <h3 className="text-lg font-semibold text-blue-900 mb-4">
              Tips Pengisian Kunci Jawaban
            </h3>
            <ul className="text-blue-800 text-sm space-y-2">
              <li>• Klik pilihan A, B, C, D, atau E untuk memilih jawaban</li>
              <li>• Klik ✕ untuk menghapus jawaban yang sudah dipilih</li>
              <li>• Gunakan Quick Pattern untuk mengisi pola jawaban cepat</li>
              <li>• Pastikan semua jawaban sudah terisi sebelum menyimpan</li>
              <li>• Kunci jawaban dapat diubah kapan saja sebelum grading</li>
            </ul>
          </div>
          
          <div className="bg-green-50 rounded-lg p-6">
            <h3 className="text-lg font-semibold text-green-900 mb-4">
              Statistik Kunci Jawaban
            </h3>
            <div className="text-green-800 text-sm space-y-2">
              <div className="flex justify-between">
                <span>Total Soal:</span>
                <span className="font-medium">{examConfig.total_questions}</span>
              </div>
              <div className="flex justify-between">
                <span>Jawaban Terisi:</span>
                <span className="font-medium">{stats.filled}</span>
              </div>
              <div className="flex justify-between">
                <span>Belum Terisi:</span>
                <span className="font-medium">{stats.total - stats.filled}</span>
              </div>
              <div className="flex justify-between border-t border-green-200 pt-2">
                <span>Progress:</span>
                <span className="font-medium">{stats.percentage.toFixed(1)}%</span>
              </div>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}