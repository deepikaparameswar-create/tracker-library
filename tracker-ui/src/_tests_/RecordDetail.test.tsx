
import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import RecordDetail from '../pages/RecordDetail'
import type { Record as TrackerRecord } from '../types/record'

const record: TrackerRecord = {
  id: 1,
  title: 'Laptop Request',
  description: 'Need a new laptop',
  owner: 'Deepika',
  category: 'hardware',
  status: 'new',
  created_at: '2026-12-20',
  updated_at: '2026-12-21',
}

describe('RecordDetail Component', () => {
  it('displays record details', () => {
    render(
      <RecordDetail
        record={record}
        onBack={vi.fn()}
        onEdit={vi.fn()}
        onTransition={vi.fn()}
      />,
    )

    expect(screen.getByRole('heading', { name: 'Laptop Request' })).toBeInTheDocument()
    expect(screen.getByText('Deepika')).toBeInTheDocument()
    expect(screen.getByText('hardware')).toBeInTheDocument()
    expect(screen.getByText('Need a new laptop')).toBeInTheDocument()
  })

  it('calls onEdit when Edit Record is clicked', () => {
    const onEdit = vi.fn()

    render(
      <RecordDetail
        record={record}
        onBack={vi.fn()}
        onEdit={onEdit}
        onTransition={vi.fn()}
      />,
    )

    fireEvent.click(screen.getByRole('button', { name: 'Edit Record' }))

    expect(onEdit).toHaveBeenCalledTimes(1)
  })

  it('calls onBack when Back to Records is clicked', () => {
    const onBack = vi.fn()

    render(
      <RecordDetail
        record={record}
        onBack={onBack}
        onEdit={vi.fn()}
        onTransition={vi.fn()}
      />,
    )

    fireEvent.click(screen.getByRole('button', { name: 'Back to Records' }))

    expect(onBack).toHaveBeenCalledTimes(1)
  })

  it('allows new record to move to In review', () => {
    const onTransition = vi.fn()

    render(
      <RecordDetail
        record={record}
        onBack={vi.fn()}
        onEdit={vi.fn()}
        onTransition={onTransition}
      />,
    )

    fireEvent.click(screen.getByRole('button', { name: 'Move to In review' }))

    expect(onTransition).toHaveBeenCalledWith('in_review')
  })

  it('allows in-review record to move to Approved or Rejected', () => {
    const onTransition = vi.fn()

    render(
      <RecordDetail
        record={{ ...record, status: 'in_review' }}
        onBack={vi.fn()}
        onEdit={vi.fn()}
        onTransition={onTransition}
      />,
    )

    expect(screen.getByRole('button', { name: 'Move to Approved' })).toBeInTheDocument()
    expect(screen.getByRole('button', { name: 'Move to Rejected' })).toBeInTheDocument()
  })

  it('allows approved record to move to Fulfilled', () => {
    const onTransition = vi.fn()

    render(
      <RecordDetail
        record={{ ...record, status: 'approved' }}
        onBack={vi.fn()}
        onEdit={vi.fn()}
        onTransition={onTransition}
      />,
    )

    fireEvent.click(screen.getByRole('button', { name: 'Move to Fulfilled' }))

    expect(onTransition).toHaveBeenCalledWith('fulfilled')
  })

  it('does not show transition buttons for fulfilled records', () => {
    render(
      <RecordDetail
        record={{ ...record, status: 'fulfilled' }}
        onBack={vi.fn()}
        onEdit={vi.fn()}
        onTransition={vi.fn()}
      />,
    )

    expect(screen.queryByRole('button', { name: /Move to/ })).not.toBeInTheDocument()
  })
})
