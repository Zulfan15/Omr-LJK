import React from 'react'

interface AnswerGridProps {
  totalQuestions: number
  answers: { [key: number]: string }
  onAnswerChange: (questionNumber: number, answer: string) => void
  disabled?: boolean
}

export default function AnswerGrid({ 
  totalQuestions, 
  answers, 
  onAnswerChange, 
  disabled = false 
}: AnswerGridProps) {
  const options = ['A', 'B', 'C', 'D', 'E']
  
  const getQuestionsPerColumn = () => {
    if (totalQuestions <= 45) return totalQuestions
    return Math.ceil(totalQuestions / 2)
  }

  const renderQuestionRow = (questionNumber: number) => {
    const selectedAnswer = answers[questionNumber]
    
    return (
      <div key={questionNumber} className="flex items-center space-x-2 py-1">
        {/* Question Number */}
        <div className="w-8 text-sm font-medium text-gray-700 text-right">
          {questionNumber}.
        </div>
        
        {/* Answer Options */}
        <div className="flex space-x-1">
          {options.map((option) => (
            <button
              key={option}
              type="button"
              disabled={disabled}
              onClick={() => onAnswerChange(questionNumber, option)}
              className={`
                w-8 h-8 rounded-full border-2 text-sm font-medium transition-colors
                ${selectedAnswer === option 
                  ? 'bg-green-500 border-green-500 text-white' 
                  : 'bg-white border-gray-300 text-gray-700 hover:border-green-400'
                }
                ${disabled ? 'opacity-50 cursor-not-allowed' : 'cursor-pointer'}
              `}
            >
              {option}
            </button>
          ))}
        </div>
        
        {/* Clear Button */}
        {selectedAnswer && !disabled && (
          <button
            type="button"
            onClick={() => onAnswerChange(questionNumber, '')}
            className="text-xs text-red-500 hover:text-red-700 ml-2"
          >
            ✕
          </button>
        )}
      </div>
    )
  }

  const renderColumn = (startQuestion: number, endQuestion: number) => {
    const questions = []
    for (let i = startQuestion; i <= endQuestion; i++) {
      questions.push(renderQuestionRow(i))
    }
    return questions
  }

  const questionsPerColumn = getQuestionsPerColumn()
  const hasSecondColumn = totalQuestions > questionsPerColumn

  return (
    <div className="bg-white p-6 rounded-lg border border-gray-200">
      <div className="mb-4 flex items-center justify-between">
        <h3 className="text-lg font-semibold text-gray-900">
          Kunci Jawaban ({totalQuestions} soal)
        </h3>
        <div className="text-sm text-gray-500">
          Klik pilihan untuk memilih jawaban
        </div>
      </div>
      
      <div className={`grid ${hasSecondColumn ? 'grid-cols-2' : 'grid-cols-1'} gap-8`}>
        {/* First Column */}
        <div className="space-y-1">
          <div className="text-sm font-medium text-gray-600 mb-2">
            Soal 1 - {questionsPerColumn}
          </div>
          {renderColumn(1, questionsPerColumn)}
        </div>
        
        {/* Second Column (if needed) */}
        {hasSecondColumn && (
          <div className="space-y-1">
            <div className="text-sm font-medium text-gray-600 mb-2">
              Soal {questionsPerColumn + 1} - {totalQuestions}
            </div>
            {renderColumn(questionsPerColumn + 1, totalQuestions)}
          </div>
        )}
      </div>
      
      {/* Summary */}
      <div className="mt-6 pt-4 border-t border-gray-200">
        <div className="flex items-center justify-between text-sm">
          <span className="text-gray-600">
            Jawaban terisi: {Object.keys(answers).filter(q => answers[parseInt(q)]).length} / {totalQuestions}
          </span>
          <div className="flex items-center space-x-4">
            <div className="flex items-center space-x-1">
              <div className="w-4 h-4 rounded-full bg-green-500"></div>
              <span className="text-gray-600">Terpilih</span>
            </div>
            <div className="flex items-center space-x-1">
              <div className="w-4 h-4 rounded-full border-2 border-gray-300"></div>
              <span className="text-gray-600">Belum dipilih</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}