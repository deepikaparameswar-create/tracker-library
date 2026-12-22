
import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import RecordTable from '../components/RecordTable'
import type { Record as TrackerRecord } from '../types/record'

const records: TrackerRecord[] = [
  {
    id: 1,
    title: 'Laptop Request',
    description: 'Need a new laptop',
    owner: 'Deepika',
    category: 'hardware',
    status: 'new',
    created_at: '2026-12-20',
    updated_at: '2026-12-20',
  },
  {
    id: 2,
    title: 'Software Access',
    description: 'Need software access',
    owner: 'Priya',
    category: 'software',
    status: 'approved',
    created_at: '2026-12-21',
    updated_at: '2026-12-21',
  },
]

describe('RecordTable Component', () => {
  it('displays all records', () => {
    render(<RecordTable records={records} onSelect={vi.fn()} />)

    expect(screen.getByText('Laptop Request')).toBeInTheDocument()
    expect(screen.getByText('Software Access')).toBeInTheDocument()
  })

  it('searches records by title', () => {
    render(<RecordTable records={records} onSelect={vi.fn()} />)

    fireEvent.change(screen.getByLabelText('Search Records'), {
      target: { value: 'Laptop' },
    })

    expect(screen.getByText('Laptop Request')).toBeInTheDocument()
    expect(screen.queryByText('Software Access')).not.toBeInTheDocument()
  })

  it('searches records by description', () => {
    render(<RecordTable records={records} onSelect={vi.fn()} />)

    fireEvent.change(screen.getByLabelText('Search Records'), {
      target: { value: 'software access' },
    })

    expect(screen.getByText('Software Access')).toBeInTheDocument()
    expect(screen.queryByText('Laptop Request')).not.toBeInTheDocument()
  })

  it('filters records by status', () => {
    render(<RecordTable records={records} onSelect={vi.fn()} />)

    fireEvent.change(screen.getByLabelText('Filter by Status'), {
      target: { value: 'approved' },
    })

    expect(screen.getByText('Software Access')).toBeInTheDocument()
    expect(screen.queryByText('Laptop Request')).not.toBeInTheDocument()
  })

  it('filters records by category', () => {
    render(<RecordTable records={records} onSelect={vi.fn()} />)

    fireEvent.change(screen.getByLabelText('Filter by Category'), {
      target: { value: 'hardware' },
    })

    expect(screen.getByText('Laptop Request')).toBeInTheDocument()
    expect(screen.queryByText('Software Access')).not.toBeInTheDocument()
  })

  it('sorts records by title', () => {
    render(<RecordTable records={records} onSelect={vi.fn()} />)

    fireEvent.change(screen.getByLabelText('Sort Records'), {
      target: { value: 'title' },
    })

    const rows = screen.getAllByRole('row')
    expect(rows[1]).toHaveTextContent('Laptop Request')
    expect(rows[2]).toHaveTextContent('Software Access')
  })

  it('calls onSelect when a record is clicked', () => {
    const onSelect = vi.fn()

    render(<RecordTable records={records} onSelect={onSelect} />)

    fireEvent.click(screen.getByRole('button', { name: 'Laptop Request' }))

    expect(onSelect).toHaveBeenCalledWith(1)
  })

  it('displays empty message when no records match', () => {
    render(<RecordTable records={[]} onSelect={vi.fn()} />)

    expect(screen.getByText('No records found.')).toBeInTheDocument()
  })
})
