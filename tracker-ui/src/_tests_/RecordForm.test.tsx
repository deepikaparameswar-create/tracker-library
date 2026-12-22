
import { describe, it, expect, vi } from 'vitest'
import { render, screen, fireEvent } from '@testing-library/react'
import RecordForm from '../components/RecordForm'
import type { Record as TrackerRecord } from '../types/record'

describe('RecordForm Component', () => {
  it('displays the create form', () => {
    render(<RecordForm onSave={vi.fn()} onCancel={vi.fn()} />)

    expect(screen.getByText('Create New Record')).toBeInTheDocument()
    expect(screen.getByLabelText('Title')).toBeInTheDocument()
    expect(screen.getByLabelText('Owner')).toBeInTheDocument()
  })

  it('saves valid form data', () => {
    const onSave = vi.fn()

    render(<RecordForm onSave={onSave} onCancel={vi.fn()} />)

    fireEvent.change(screen.getByLabelText('Title'), {
      target: { value: 'Laptop Request' },
    })
    fireEvent.change(screen.getByLabelText('Description'), {
      target: { value: 'Need a new laptop' },
    })
    fireEvent.change(screen.getByLabelText('Owner'), {
      target: { value: 'Deepika' },
    })

    fireEvent.click(screen.getByRole('button', { name: 'Save Record' }))

    expect(onSave).toHaveBeenCalledWith({
      title: 'Laptop Request',
      description: 'Need a new laptop',
      owner: 'Deepika',
      category: 'hardware',
    })
  })

  it('shows an error for a short title', () => {
    render(<RecordForm onSave={vi.fn()} onCancel={vi.fn()} />)

    fireEvent.change(screen.getByLabelText('Title'), {
      target: { value: 'AB' },
    })
    fireEvent.change(screen.getByLabelText('Owner'), {
      target: { value: 'Deepika' },
    })

    fireEvent.click(screen.getByRole('button', { name: 'Save Record' }))

    expect(screen.getByRole('alert')).toHaveTextContent(
      'Title must be between 3 and 120 characters.',
    )
  })

  it('shows an error when owner is empty', () => {
    render(<RecordForm onSave={vi.fn()} onCancel={vi.fn()} />)

    fireEvent.change(screen.getByLabelText('Title'), {
      target: { value: 'Laptop Request' },
    })

    fireEvent.click(screen.getByRole('button', { name: 'Save Record' }))

    expect(screen.getByRole('alert')).toHaveTextContent(
      'Owner must be between 1 and 80 characters.',
    )
  })

  it('trims whitespace before saving', () => {
    const onSave = vi.fn()

    render(<RecordForm onSave={onSave} onCancel={vi.fn()} />)

    fireEvent.change(screen.getByLabelText('Title'), {
      target: { value: '  Laptop Request  ' },
    })
    fireEvent.change(screen.getByLabelText('Owner'), {
      target: { value: '  Deepika  ' },
    })

    fireEvent.click(screen.getByRole('button', { name: 'Save Record' }))

    expect(onSave).toHaveBeenCalledWith({
      title: 'Laptop Request',
      description: '',
      owner: 'Deepika',
      category: 'hardware',
    })
  })

  it('displays existing record data in edit mode', () => {
    const record: TrackerRecord = {
      id: 1,
      title: 'Laptop Request',
      description: 'Need a laptop',
      owner: 'Deepika',
      category: 'hardware',
      status: 'new',
      created_at: '2026-12-20',
      updated_at: '2026-12-20',
    }

    render(
      <RecordForm
        record={record}
        onSave={vi.fn()}
        onCancel={vi.fn()}
      />,
    )

    expect(screen.getByText('Edit Record')).toBeInTheDocument()
    expect(screen.getByLabelText('Title')).toHaveValue('Laptop Request')
    expect(screen.getByLabelText('Owner')).toHaveValue('Deepika')
  })

  it('calls onCancel when Cancel is clicked', () => {
    const onCancel = vi.fn()

    render(<RecordForm onSave={vi.fn()} onCancel={onCancel} />)

    fireEvent.click(screen.getByRole('button', { name: 'Cancel' }))

    expect(onCancel).toHaveBeenCalledTimes(1)
  })
})
