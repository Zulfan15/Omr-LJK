import React, { useState } from 'react'
import { Upload, FileText, CheckCircle, AlertCircle, Loader2, Image } from 'lucide-react'
import toast from 'react-hot-toast'

interface GradingResult {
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

export default function UploadPage() {
  const [selectedFile, setSelectedFile] = useState<File | null>(null)
  const [studentId, setStudentId] = useState('')
  const [isUploading, setIsUploading] = useState(false)
  const [result, setResult] = useState<GradingResult | null>(null)
  const [previewUrl, setPreviewUrl] = useState<string | null>(null)

  // Template upload state
  const [templateFile, setTemplateFile] = useState<File | null>(null)
  const [isUploadingTemplate, setIsUploadingTemplate] = useState(false)
  const [templatePreview, setTemplatePreview] = useState<string | null>(null)

  const handleFileChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      setSelectedFile(file)
      setResult(null)
      
      // Create preview
      const reader = new FileReader()
      reader.onloadend = () => {
        setPreviewUrl(reader.result as string)
      }
      reader.readAsDataURL(file)
    }
  }

  const handleTemplateChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0]
    if (file) {
      setTemplateFile(file)
      
      // Create preview
      const reader = new FileReader()
      reader.onloadend = () => {
        setTemplatePreview(reader.result as string)
      }
      reader.readAsDataURL(file)
    }
  }

  const handleTemplateUpload = async () => {
    if (!templateFile) {
      toast.error('Pilih file template terlebih dahulu')
      return
    }

    setIsUploadingTemplate(true)
    const formData = new FormData()
    formData.append('file', templateFile)

    try {
      const response = await fetch('/api/template', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || 'Upload template gagal')
      }

      const data = await response.json()
      toast.success('Template berhasil diupload dan diproses!')
      console.log('Template ROI:', data.roi_data)
      
      setTemplateFile(null)
      setTemplatePreview(null)
    } catch (error: any) {
      toast.error(error.message || 'Gagal upload template')
      console.error('Upload error:', error)
    } finally {
      setIsUploadingTemplate(false)
    }
  }

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault()

    if (!selectedFile) {
      toast.error('Pilih file lembar jawaban terlebih dahulu')
      return
    }

    if (!studentId.trim()) {
      toast.error('Masukkan ID siswa')
      return
    }

    setIsUploading(true)
    const formData = new FormData()
    formData.append('file', selectedFile)
    formData.append('student_id', studentId)

    try {
      const response = await fetch('/api/grade', {
        method: 'POST',
        body: formData,
      })

      if (!response.ok) {
        const error = await response.json()
        throw new Error(error.detail || 'Grading gagal')
      }

      const data = await response.json()
      setResult(data)
      toast.success(`Penilaian selesai! Nilai: ${data.score}`)
    } catch (error: any) {
      toast.error(error.message || 'Gagal memproses lembar jawaban')
      console.error('Grading error:', error)
    } finally {
      setIsUploading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        <div className="mb-8">
          <h1 className="text-3xl font-bold text-gray-900">Upload Lembar Jawaban</h1>
          <p className="mt-2 text-gray-600">
            Upload template LJK (sekali) dan lembar jawaban siswa untuk penilaian otomatis
          </p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-8">
          {/* Template Upload Section */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-xl font-semibold flex items-center">
                <Image className="mr-2 h-5 w-5" />
                Upload Template LJK
              </h2>
              <p className="text-sm text-gray-600 mt-1">
                Upload template Ljk_contoh.jpg untuk generate ROI (hanya sekali)
              </p>
            </div>
            <div className="card-body">
              <div className="space-y-4">
                <div>
                  <label className="form-label">Pilih Template (JPG/PNG)</label>
                  <input
                    type="file"
                    accept="image/jpeg,image/png"
                    onChange={handleTemplateChange}
                    className="form-input"
                    disabled={isUploadingTemplate}
                  />
                </div>

                {templatePreview && (
                  <div>
                    <label className="form-label">Preview Template</label>
                    <img
                      src={templatePreview}
                      alt="Template Preview"
                      className="w-full h-64 object-contain border border-gray-300 rounded"
                    />
                  </div>
                )}

                <button
                  onClick={handleTemplateUpload}
                  disabled={!templateFile || isUploadingTemplate}
                  className="btn-primary w-full"
                >
                  {isUploadingTemplate ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Processing Template...
                    </>
                  ) : (
                    <>
                      <Upload className="mr-2 h-4 w-4" />
                      Upload Template
                    </>
                  )}
                </button>
              </div>
            </div>
          </div>

          {/* Student Answer Sheet Upload */}
          <div className="card">
            <div className="card-header">
              <h2 className="text-xl font-semibold flex items-center">
                <FileText className="mr-2 h-5 w-5" />
                Upload Lembar Jawaban Siswa
              </h2>
            </div>
            <div className="card-body">
              <form onSubmit={handleSubmit} className="space-y-4">
                <div>
                  <label className="form-label">ID Siswa / Nama</label>
                  <input
                    type="text"
                    value={studentId}
                    onChange={(e) => setStudentId(e.target.value)}
                    placeholder="Masukkan ID siswa atau nama"
                    className="form-input"
                    disabled={isUploading}
                  />
                </div>

                <div>
                  <label className="form-label">Lembar Jawaban (JPG/PNG)</label>
                  <input
                    type="file"
                    accept="image/jpeg,image/png"
                    onChange={handleFileChange}
                    className="form-input"
                    disabled={isUploading}
                  />
                </div>

                {previewUrl && (
                  <div>
                    <label className="form-label">Preview</label>
                    <img
                      src={previewUrl}
                      alt="Preview"
                      className="w-full h-64 object-contain border border-gray-300 rounded"
                    />
                  </div>
                )}

                <button
                  type="submit"
                  disabled={!selectedFile || !studentId || isUploading}
                  className="btn-success w-full"
                >
                  {isUploading ? (
                    <>
                      <Loader2 className="mr-2 h-4 w-4 animate-spin" />
                      Memproses...
                    </>
                  ) : (
                    <>
                      <CheckCircle className="mr-2 h-4 w-4" />
                      Proses & Nilai
                    </>
                  )}
                </button>
              </form>
            </div>
          </div>
        </div>

        {/* Results Section */}
        {result && (
          <div className="mt-8 card">
            <div className="card-header bg-green-50">
              <h2 className="text-xl font-semibold text-green-900 flex items-center">
                <CheckCircle className="mr-2 h-5 w-5 text-green-600" />
                Hasil Penilaian
              </h2>
            </div>
            <div className="card-body">
              <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
                <div className="text-center p-4 bg-blue-50 rounded-lg">
                  <p className="text-sm text-gray-600">ID Siswa</p>
                  <p className="text-xl font-bold text-blue-900">{result.student_id}</p>
                </div>
                <div className="text-center p-4 bg-green-50 rounded-lg">
                  <p className="text-sm text-gray-600">Nilai</p>
                  <p className="text-xl font-bold text-green-900">{result.score}</p>
                </div>
                <div className="text-center p-4 bg-purple-50 rounded-lg">
                  <p className="text-sm text-gray-600">Persentase</p>
                  <p className="text-xl font-bold text-purple-900">{result.percentage.toFixed(2)}%</p>
                </div>
                <div className="text-center p-4 bg-orange-50 rounded-lg">
                  <p className="text-sm text-gray-600">Benar</p>
                  <p className="text-xl font-bold text-orange-900">
                    {result.correct_answers}/{result.total_questions}
                  </p>
                </div>
              </div>

              {/* Detailed Results */}
              <div>
                <h3 className="font-semibold mb-3">Detail Jawaban</h3>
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
                      {result.items.map((item) => (
                        <tr key={item.question} className={item.is_correct ? 'bg-green-50' : 'bg-red-50'}>
                          <td className="px-4 py-2 text-sm">{item.question}</td>
                          <td className="px-4 py-2 text-sm font-medium">{item.student_answer}</td>
                          <td className="px-4 py-2 text-sm font-medium">{item.correct_answer}</td>
                          <td className="px-4 py-2 text-sm">
                            {item.is_correct ? (
                              <span className="badge-success">Benar</span>
                            ) : (
                              <span className="badge-danger">Salah</span>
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

        {/* Instructions */}
        <div className="mt-8 bg-blue-50 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-blue-900 mb-3">
            Petunjuk Upload
          </h3>
          <ul className="list-disc list-inside space-y-2 text-blue-800 text-sm">
            <li>Upload template LJK (Ljk_contoh.jpg) terlebih dahulu untuk generate ROI</li>
            <li>Template hanya perlu diupload sekali, sistem akan menyimpannya</li>
            <li>Pastikan konfigurasi ujian dan kunci jawaban sudah diatur</li>
            <li>File harus berformat JPG atau PNG</li>
            <li>Pastikan scan jelas dan tidak terpotong</li>
            <li>ID siswa digunakan untuk identifikasi hasil</li>
            <li>Hasil akan otomatis tersimpan dan bisa dilihat di halaman Results</li>
          </ul>
        </div>
      </div>
    </div>
  )
}
