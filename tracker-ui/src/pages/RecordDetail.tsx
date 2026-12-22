
import type {
  Record as TrackerRecord,
  RecordStatus,
} from '../types/record'

interface RecordDetailProps {
  record: TrackerRecord
  onBack: () => void
  onEdit: () => void
  onTransition: (status: RecordStatus) => void
}

function RecordDetail({
  record,
  onBack,
  onEdit,
  onTransition,
}: RecordDetailProps) {
  const transitions: Record<RecordStatus, RecordStatus[]> = {
    new: ['in_review'],
    in_review: ['approved', 'rejected'],
    approved: ['fulfilled'],
    fulfilled: [],
    rejected: [],
  }

  const availableTransitions = transitions[record.status]

  return (
    <section>
      <h2>{record.title}</h2>

      <p><strong>ID:</strong> {record.id}</p>
      <p><strong>Owner:</strong> {record.owner}</p>
      <p><strong>Category:</strong> {record.category}</p>
      <p><strong>Status:</strong> {record.status}</p>
      <p><strong>Description:</strong> {record.description}</p>
      <p><strong>Created:</strong> {record.created_at}</p>
      <p><strong>Updated:</strong> {record.updated_at}</p>

      <button onClick={onEdit}>Edit Record</button>

      {availableTransitions.map((status) => (
        <button key={status} onClick={() => onTransition(status)}>
          Move to {status === 'in_review'
            ? 'In review'
            : status.charAt(0).toUpperCase() + status.slice(1)}
        </button>
      ))}

      <button onClick={onBack}>Back to Records</button>
    </section>
  )
}

export default RecordDetail
