import React, { useState, useEffect } from 'react'
import Link from 'next/link'
import { CheckCircle, AlertCircle, Upload, Settings, Key, BarChart3 } from 'lucide-react'

interface HealthStatus {
  status: string
  message: string
}

export default function Home() {
  const [healthStatus, setHealthStatus] = useState<HealthStatus | null>(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    checkHealth()
  }, [])

  const checkHealth = async () => {
    try {
      const response = await fetch('/api/health')
      const data = await response.json()
      setHealthStatus(data)
    } catch (error) {
      setHealthStatus({
        status: 'error',
        message: 'Cannot connect to backend server'
      })
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="min-h-screen bg-gray-50">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 py-12">
        {/* Header */}
        <div className="text-center mb-12">
          <h1 className="text-4xl font-bold text-gray-900 mb-4">
            Smart OMR System
          </h1>
          <p className="text-xl text-gray-600 mb-6">
            Sistem Pendeteksi Lembar Jawaban Komputer Menggunakan OMR
          </p>
          <p className="text-sm text-gray-500">
            Berbasis Pipeline: Canny Edge → Threshold → Contour Sorting
          </p>
          
          {/* Health Status */}
          <div className="mt-6 inline-flex items-center space-x-2">
            {loading ? (
              <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-blue-600"></div>
            ) : healthStatus?.status === 'healthy' ? (
              <CheckCircle className="h-5 w-5 text-green-500" />
            ) : (
              <AlertCircle className="h-5 w-5 text-red-500" />
            )}
            <span className={loading ? 'text-gray-500' : healthStatus?.status === 'healthy' ? 'text-green-600' : 'text-red-600'}>
              {loading ? 'Checking connection...' : healthStatus?.message}
            </span>
          </div>
        </div>

        {/* Navigation Cards */}
        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-12">
          <NavigationCard
            href="/config"
            icon={<Settings className="h-8 w-8" />}
            title="Pengaturan Ujian"
            description="Atur jumlah soal, nilai, dan konfigurasi ujian"
            color="blue"
          />
          
          <NavigationCard
            href="/answer-key"
            icon={<Key className="h-8 w-8" />}
            title="Kunci Jawaban"
            description="Input kunci jawaban untuk soal ujian"
            color="green"
          />
          
          <NavigationCard
            href="/upload"
            icon={<Upload className="h-8 w-8" />}
            title="Upload LJK"
            description="Upload dan proses lembar jawaban siswa"
            color="purple"
          />
          
          <NavigationCard
            href="/results"
            icon={<BarChart3 className="h-8 w-8" />}
            title="Hasil Nilai"
            description="Lihat hasil penilaian dan export data"
            color="orange"
          />
        </div>

        {/* Features */}
        <div className="bg-white rounded-lg shadow-md p-8">
          <h2 className="text-2xl font-bold text-gray-900 mb-6">
            Fitur Smart OMR System
          </h2>
          
          <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
            <FeatureItem
              title="Template Processing"
              description="Deteksi otomatis ROI dari template Ljk_contoh.jpg"
            />
            <FeatureItem
              title="Computer Vision Pipeline"
              description="Canny Edge → Threshold → Contour Sorting sesuai penelitian JATISI"
            />
            <FeatureItem
              title="Accurate Detection"
              description="Akurasi ≥ 97% dengan deteksi bubble berdasarkan fill-ratio"
            />
            <FeatureItem
              title="Flexible Configuration"
              description="Jumlah soal fleksibel (40, 60, 100, dst) dari total 180 soal"
            />
            <FeatureItem
              title="Smart Analysis"
              description="Deteksi jawaban ambigu, kosong, dan error secara otomatis"
            />
            <FeatureItem
              title="Export Results"
              description="Export hasil ke Excel dengan rekap nilai dan persentase"
            />
          </div>
        </div>

        {/* Instructions */}
        <div className="mt-12 bg-blue-50 rounded-lg p-6">
          <h3 className="text-lg font-semibold text-blue-900 mb-4">
            Cara Menggunakan System
          </h3>
          <ol className="list-decimal list-inside space-y-2 text-blue-800">
            <li>Konfigurasi ujian dengan menentukan jumlah soal aktif</li>
            <li>Input kunci jawaban untuk setiap soal</li>
            <li>Upload template LJK (Ljk_contoh.jpg) sekali</li>
            <li>Upload hasil scan lembar jawaban siswa</li>
            <li>Sistem akan memproses dan memberikan nilai otomatis</li>
            <li>Export hasil ke Excel untuk analisis lebih lanjut</li>
          </ol>
        </div>
      </div>
    </div>
  )
}

interface NavigationCardProps {
  href: string
  icon: React.ReactNode
  title: string
  description: string
  color: 'blue' | 'green' | 'purple' | 'orange'
}

function NavigationCard({ href, icon, title, description, color }: NavigationCardProps) {
  const colorClasses = {
    blue: 'text-blue-600 bg-blue-50 hover:bg-blue-100',
    green: 'text-green-600 bg-green-50 hover:bg-green-100',
    purple: 'text-purple-600 bg-purple-50 hover:bg-purple-100',
    orange: 'text-orange-600 bg-orange-50 hover:bg-orange-100'
  }

  return (
    <Link href={href} className="block">
      <div className={`card hover:shadow-lg transition-shadow cursor-pointer ${colorClasses[color]}`}>
        <div className="card-body text-center">
          <div className="mx-auto mb-4">
            {icon}
          </div>
          <h3 className="text-lg font-semibold mb-2">{title}</h3>
          <p className="text-sm text-gray-600">{description}</p>
        </div>
      </div>
    </Link>
  )
}

interface FeatureItemProps {
  title: string
  description: string
}

function FeatureItem({ title, description }: FeatureItemProps) {
  return (
    <div className="p-4 border border-gray-200 rounded-lg">
      <h4 className="font-semibold text-gray-900 mb-2">{title}</h4>
      <p className="text-sm text-gray-600">{description}</p>
    </div>
  )
}