import RecordForm from '../components/RecordForm'
import type { Category } from '../types/record'

interface RecordNewProps {
  onSave: (data: {
    title: string
    description: string
    owner: string
    category: Category
  }) => void
  onCancel: () => void
}

function RecordNew({ onSave, onCancel }: RecordNewProps) {
  return (
    <main>
      <h1>New Record</h1>
      <RecordForm onSave={onSave} onCancel={onCancel} />
    </main>
  )
}

export default RecordNew