import React, { useState, useEffect } from 'react'
import { BarChart3, Download, Loader2, RefreshCw, CheckCircle, XCircle } from 'lucide-react'
import toast from 'react-hot-toast'

interface Result {
  student_id: string
  score: number
  percentage: number
  total_questions: number
  correct_answers: number
  items: Array<{
    question: number
    student_answer: string
    correct_answer: string
    is_correct: boolean
  }>
  created_at: string
}

export default function ResultsPage() {
  const [results, setResults] = useState<Result[]>([])
  const [loading, setLoading] = useState(true)
  const [exporting, setExporting] = useState(false)
  const [selectedResult, setSelectedResult] = useState<Result | null>(null)

  useEffect(() => {
    loadResults()
  }, [])

  const loadResults = async () => {
    setLoading(true)
    try {
      const response = await fetch('/api/results')
      if (!response.ok) {
        throw new Error('Gagal memuat hasil')
      }
      const data = await response.json()
      setResults(data.results || [])
    } catch (error: any) {
      toast.error(error.message || 'Gagal memuat hasil')
      console.error('Load results error:', error)
    } finally {
      setLoading(false)
    }
  }

  const handleExport = async () => {
    setExporting(true)
    try {
      const response = await fetch('/api/export')
      if (!response.ok) {
        throw new Error('Gagal export hasil')
      }
      
      const blob = await response.blob()
      const url = window.URL.createObjectURL(blob)
      const a = document.createElement('a')
      a.href = url
      a.download = 'omr_results.xlsx'
      document.body.appendChild(a)
      a.click()
      window.URL.revokeObjectURL(url)
      document.body.removeChild(a)
      
      toast.success('Hasil berhasil di-export ke Excel!')
    } catch (error: any) {
      toast.error(error.message || 'Gagal export hasil')
      console.error('Export error:', error)
    } finally {
      setExporting(false)
    }
  }

  const formatDate = (dateString: string) => {
    const date = new Date(dateString)
    return date.toLocaleString('id-ID')
  }

  const getScoreColor = (percentage: number) => {
    if (percentage >= 80) return 'text-green-600'
    if (percentage >= 60) return 'text-blue-600'
    if (percentage >= 40) return 'text-yellow-600'
    return 'text-red-600'
  }

  const getScoreBadge = (percentage: number) => {
    if (percentage >= 80) return 'badge-success'
    if (percentage >= 60) return 'badge bg-blue-100 text-blue-800'
    if (percentage >= 40) return 'badge-warning'
    return 'badge-danger'
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="mb-8 flex justify-between items-center">
          <div>
            <h1 className="text-3xl font-bold text-gray-900">Hasil Penilaian</h1>
            <p className="mt-2 text-gray-600">
              Rekap hasil penilaian lembar jawaban siswa
            </p>
          </div>
          <div className="flex space-x-3">
            <button
              onClick={loadResults}
              disabled={loading}
              className="btn-secondary"
            >
              <RefreshCw className={`mr-2 h-4 w-4 ${loading ? 'animate-spin' : ''}`} />
              Refresh
            </button>
            <button
              onClick={handleExport}
              disabled={exporting || results.length === 0}
              className="btn-success"
            >
              {exporting ? (
                <>
                  <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                  Exporting...
                </>
              ) : (
                <>
                  <Download className="mr-2 h-4 w-4" />
                  Export Excel
                </>
              )}
            </button>
          </div>
        </div>

        {loading ? (
          <div className="flex justify-center items-center py-12">
            <Loader2 className="h-8 w-8 animate-spin text-blue-600" />
          </div>
        ) : results.length === 0 ? (
          <div className="card">
            <div className="card-body text-center py-12">
              <BarChart3 className="mx-auto h-12 w-12 text-gray-400 mb-4" />
              <h3 className="text-lg font-medium text-gray-900 mb-2">
                Belum Ada Hasil
              </h3>
              <p className="text-gray-600">
                Upload lembar jawaban siswa untuk melihat hasil penilaian
              </p>
            </div>
          </div>
        ) : (
          <>
            {/* Statistics Cards */}
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
              <div className="card bg-blue-50">
                <div className="card-body text-center">
                  <p className="text-sm text-gray-600">Total Siswa</p>
                  <p className="text-3xl font-bold text-blue-900">{results.length}</p>
                </div>
              </div>
              <div className="card bg-green-50">
                <div className="card-body text-center">
                  <p className="text-sm text-gray-600">Rata-rata Nilai</p>
                  <p className="text-3xl font-bold text-green-900">
                    {(results.reduce((sum, r) => sum + r.score, 0) / results.length).toFixed(2)}
                  </p>
                </div>
              </div>
              <div className="card bg-purple-50">
                <div className="card-body text-center">
                  <p className="text-sm text-gray-600">Rata-rata %</p>
                  <p className="text-3xl font-bold text-purple-900">
                    {(results.reduce((sum, r) => sum + r.percentage, 0) / results.length).toFixed(2)}%
                  </p>
                </div>
              </div>
              <div className="card bg-orange-50">
                <div className="card-body text-center">
                  <p className="text-sm text-gray-600">Nilai Tertinggi</p>
                  <p className="text-3xl font-bold text-orange-900">
                    {Math.max(...results.map(r => r.score))}
                  </p>
                </div>
              </div>
            </div>

            {/* Results Table */}
            <div className="card">
              <div className="card-header">
                <h2 className="text-xl font-semibold">Daftar Hasil Penilaian</h2>
              </div>
              <div className="card-body overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200">
                  <thead className="bg-gray-50">
                    <tr>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        ID Siswa
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Nilai
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Persentase
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Benar/Total
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Waktu
                      </th>
                      <th className="px-6 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                        Aksi
                      </th>
                    </tr>
                  </thead>
                  <tbody className="bg-white divide-y divide-gray-200">
                    {results.map((result, index) => (
                      <tr key={index} className="hover:bg-gray-50">
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className="text-sm font-medium text-gray-900">
                            {result.student_id}
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <div className={`text-sm font-bold ${getScoreColor(result.percentage)}`}>
                            {result.score}
                          </div>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap">
                          <span className={getScoreBadge(result.percentage)}>
                            {result.percentage.toFixed(2)}%
                          </span>
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-900">
                          {result.correct_answers} / {result.total_questions}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm text-gray-500">
                          {formatDate(result.created_at)}
                        </td>
                        <td className="px-6 py-4 whitespace-nowrap text-sm">
                          <button
                            onClick={() => setSelectedResult(result)}
                            className="text-blue-600 hover:text-blue-900"
                          >
                            Detail
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </div>
          </>
        )}

        {/* Detail Modal */}
        {selectedResult && (
          <div className="fixed inset-0 bg-black bg-opacity-50 flex items-center justify-center p-4 z-50">
            <div className="bg-white rounded-lg max-w-4xl w-full max-h-[90vh] overflow-y-auto">
              <div className="sticky top-0 bg-white border-b border-gray-200 px-6 py-4 flex justify-between items-center">
                <h3 className="text-xl font-semibold">
                  Detail Jawaban - {selectedResult.student_id}
                </h3>
                <button
                  onClick={() => setSelectedResult(null)}
                  className="text-gray-400 hover:text-gray-600"
                >
                  <XCircle className="h-6 w-6" />
                </button>
              </div>
              
              <div className="p-6">
                <div className="grid grid-cols-4 gap-4 mb-6">
                  <div className="text-center p-4 bg-blue-50 rounded-lg">
                    <p className="text-sm text-gray-600">Nilai</p>
                    <p className="text-2xl font-bold text-blue-900">{selectedResult.score}</p>
                  </div>
                  <div className="text-center p-4 bg-green-50 rounded-lg">
                    <p className="text-sm text-gray-600">Persentase</p>
                    <p className="text-2xl font-bold text-green-900">
                      {selectedResult.percentage.toFixed(2)}%
                    </p>
                  </div>
                  <div className="text-center p-4 bg-purple-50 rounded-lg">
                    <p className="text-sm text-gray-600">Benar</p>
                    <p className="text-2xl font-bold text-purple-900">
                      {selectedResult.correct_answers}
                    </p>
                  </div>
                  <div className="text-center p-4 bg-orange-50 rounded-lg">
                    <p className="text-sm text-gray-600">Salah</p>
                    <p className="text-2xl font-bold text-orange-900">
                      {selectedResult.total_questions - selectedResult.correct_answers}
                    </p>
                  </div>
                </div>

                <div className="overflow-x-auto">
                  <table className="min-w-full divide-y divide-gray-200">
                    <thead className="bg-gray-50">
                      <tr>
                        <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">
                          No
                        </th>
                        <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">
                          Jawaban Siswa
                        </th>
                        <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">
                          Kunci Jawaban
                        </th>
                        <th className="px-4 py-2 text-left text-xs font-medium text-gray-500 uppercase">
                          Status
                        </th>
                      </tr>
                    </thead>
                    <tbody className="bg-white divide-y divide-gray-200">
                      {selectedResult.items.map((item) => (
                        <tr key={item.question} className={item.is_correct ? 'bg-green-50' : 'bg-red-50'}>
                          <td className="px-4 py-2 text-sm">{item.question}</td>
                          <td className="px-4 py-2 text-sm font-medium">{item.student_answer}</td>
                          <td className="px-4 py-2 text-sm font-medium">{item.correct_answer}</td>
                          <td className="px-4 py-2 text-sm">
                            {item.is_correct ? (
                              <CheckCircle className="h-5 w-5 text-green-600" />
                            ) : (
                              <XCircle className="h-5 w-5 text-red-600" />
                            )}
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          </div>
        )}
      </div>
    </div>
  )
}
