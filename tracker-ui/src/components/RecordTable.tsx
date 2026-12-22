
import { useState } from 'react'
import type { Record as TrackerRecord } from '../types/record'
import './RecordTable.css'

interface RecordTableProps {
  records: TrackerRecord[]
  onSelect: (id: number) => void
}

function RecordTable({ records, onSelect }: RecordTableProps) {
  const [search, setSearch] = useState('')
  const [statusFilter, setStatusFilter] = useState('all')
  const [categoryFilter, setCategoryFilter] = useState('all')
  const [sortBy, setSortBy] = useState('-id')
  const [page, setPage] = useState(0)

  const pageSize = 10

  const filteredRecords = records.filter((record) => {
    const matchesSearch =
      `${record.title} ${record.description}`
        .toLowerCase()
        .includes(search.toLowerCase())

    const matchesStatus =
      statusFilter === 'all' || record.status === statusFilter

    const matchesCategory =
      categoryFilter === 'all' || record.category === categoryFilter

    return matchesSearch && matchesStatus && matchesCategory
  })

  const sortedRecords = [...filteredRecords].sort((a, b) => {
    switch (sortBy) {
      case 'id':
        return a.id - b.id
      case '-id':
        return b.id - a.id
      case 'title':
        return a.title.localeCompare(b.title)
      case '-title':
        return b.title.localeCompare(a.title)
      case 'created_at':
        return a.created_at.localeCompare(b.created_at)
      case '-created_at':
        return b.created_at.localeCompare(a.created_at)
      default:
        return 0
    }
  })

  const totalPages = Math.ceil(sortedRecords.length / pageSize)
  const startIndex = page * pageSize
  const visibleRecords = sortedRecords.slice(
    startIndex,
    startIndex + pageSize,
  )

  const startItem = sortedRecords.length === 0 ? 0 : startIndex + 1
  const endItem = Math.min(startIndex + pageSize, sortedRecords.length)

  return (
    <section>
      <label htmlFor="record-search">Search Records</label>
      <input
        id="record-search"
        type="text"
        placeholder="Search by title or description..."
        value={search}
        onChange={(event) => {
          setSearch(event.target.value)
          setPage(0)
        }}
      />

      <label htmlFor="status-filter">Filter by Status</label>
      <select
        id="status-filter"
        value={statusFilter}
        onChange={(event) => {
          setStatusFilter(event.target.value)
          setPage(0)
        }}
      >
        <option value="all">All</option>
        <option value="new">New</option>
        <option value="in_review">In Review</option>
        <option value="approved">Approved</option>
        <option value="fulfilled">Fulfilled</option>
        <option value="rejected">Rejected</option>
      </select>

      <label htmlFor="category-filter">Filter by Category</label>
      <select
        id="category-filter"
        value={categoryFilter}
        onChange={(event) => {
          setCategoryFilter(event.target.value)
          setPage(0)
        }}
      >
        <option value="all">All</option>
        <option value="hardware">Hardware</option>
        <option value="software">Software</option>
        <option value="access">Access</option>
        <option value="other">Other</option>
      </select>

      <label htmlFor="sort-filter">Sort Records</label>
      <select
        id="sort-filter"
        value={sortBy}
        onChange={(event) => {
          setSortBy(event.target.value)
          setPage(0)
        }}
      >
        <option value="id">ID (Oldest First)</option>
        <option value="-id">ID (Newest First)</option>
        <option value="created_at">Created (Oldest First)</option>
        <option value="-created_at">Created (Newest First)</option>
        <option value="title">Title (A-Z)</option>
        <option value="-title">Title (Z-A)</option>
      </select>

      <table>
        <thead>
          <tr>
            <th>Title</th>
            <th>Owner</th>
            <th>Category</th>
            <th>Status</th>
            <th>Updated</th>
          </tr>
        </thead>

        <tbody>
          {visibleRecords.length > 0 ? (
            visibleRecords.map((record) => (
              <tr key={record.id}>
                <td>
                  <button onClick={() => onSelect(record.id)}>
                    {record.title}
                  </button>
                </td>
                <td>{record.owner}</td>
                <td>{record.category}</td>
                <td>{record.status}</td>
                <td>{record.updated_at}</td>
              </tr>
            ))
          ) : (
            <tr>
              <td colSpan={5}>No records found.</td>
            </tr>
          )}
        </tbody>
      </table>

      <p>
        Showing {startItem}-{endItem} of {sortedRecords.length} records
      </p>

      <button
        onClick={() => setPage((current) => current - 1)}
        disabled={page === 0}
      >
        Previous
      </button>

      <button
        onClick={() => setPage((current) => current + 1)}
        disabled={page >= totalPages - 1}
      >
        Next
      </button>
    </section>
  )
}

export default RecordTable
