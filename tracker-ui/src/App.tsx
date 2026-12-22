import { useState } from 'react'
import {
  getRecords,
  createRecord,
  updateRecord,
  transitionRecord,
} from './services/recordService'

import type { Category, RecordStatus } from './types/record'
import RecordList from './pages/RecordList'
import RecordDetail from './pages/RecordDetail'
import RecordNew from './pages/RecordNew'
import RecordEdit from './pages/RecordEdit'
import NotFound from './pages/NotFound'
import './App.css'

function App() {
  const [records, setRecords] = useState(() => getRecords())
  const [message, setMessage] = useState('')

  const path = window.location.pathname
  const id = Number(path.split('/')[2])

  const selectedRecord = records.items.find(
    (record) => record.id === id,
  )

  function handleCreate(data: {
    title: string
    description: string
    owner: string
    category: Category
  }) {
    createRecord(data)
    setRecords(getRecords())
    window.location.href = '/records'
  }

  function handleEdit(data: {
    title: string
    description: string
    owner: string
    category: Category
  }) {
    if (!selectedRecord) return

    updateRecord(selectedRecord.id, data)
    setRecords(getRecords())
    window.location.href = `/records/${selectedRecord.id}`
  }

  function handleTransition(status: RecordStatus) {
    if (!selectedRecord) return

    const updated = transitionRecord(selectedRecord.id, status)

    if (!updated) {
      setMessage('That change is no longer allowed.')
    } else {
      setMessage('Status updated')
    }

    setRecords(getRecords())
  }

  if (path === '/records') {
    return (
      <>
        <RecordList
          records={records.items}
          onSelect={(recordId) => {
            window.location.href = `/records/${recordId}`
          }}
        />
        <button onClick={() => {
          window.location.href = '/records/new'
        }}>
          New Record
        </button>
      </>
    )
  }

  if (path === '/records/new') {
    return (
      <RecordNew
        onSave={handleCreate}
        onCancel={() => {
          window.location.href = '/records'
        }}
      />
    )
  }

  if (path === `/records/${id}` && selectedRecord) {
    return (
      <main>
        <h1>Record Details</h1>
        {message && <p role="status">{message}</p>}
        <RecordDetail
          record={selectedRecord}
          onBack={() => {
            window.location.href = '/records'
          }}
          onEdit={() => {
            window.location.href = `/records/${selectedRecord.id}/edit`
          }}
          onTransition={handleTransition}
        />
      </main>
    )
  }

  if (path === `/records/${id}/edit` && selectedRecord) {
    return (
      <RecordEdit
        record={selectedRecord}
        onSave={handleEdit}
        onCancel={() => {
          window.location.href = `/records/${selectedRecord.id}`
        }}
      />
    )
  }

  return <NotFound />
}

export default App