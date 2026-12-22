import RecordForm from '../components/RecordForm'
import type { Record as TrackerRecord, Category } from '../types/record'

interface RecordEditProps {
  record: TrackerRecord
  onSave: (data: {
    title: string
    description: string
    owner: string
    category: Category
  }) => void
  onCancel: () => void
}

function RecordEdit({ record, onSave, onCancel }: RecordEditProps) {
  return (
    <main>
      <h1>Edit record</h1>
      <RecordForm
        record={record}
        onSave={onSave}
        onCancel={onCancel}
      />
    </main>
  )
}

export default RecordEdit