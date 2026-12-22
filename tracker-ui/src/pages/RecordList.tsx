import RecordTable from '../components/RecordTable'
import type { Record as TrackerRecord } from '../types/record'

interface RecordListProps {
  records: TrackerRecord[]
  onSelect: (id: number) => void
}

function RecordList({ records, onSelect }: RecordListProps) {
  return (
    <main>
      <h1>Records</h1>
      <RecordTable records={records} onSelect={onSelect} />
    </main>
  )
}

export default RecordList