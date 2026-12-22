
import { useState } from 'react'
import type { Category, Record as TrackerRecord } from '../types/record'

interface RecordFormProps {
  onSave: (data: {
    title: string
    description: string
    owner: string
    category: Category
  }) => void
  onCancel: () => void
  record?: TrackerRecord
}

function RecordForm({ onSave, onCancel, record }: RecordFormProps) {
  const [title, setTitle] = useState(record?.title ?? '')
  const [description, setDescription] = useState(record?.description ?? '')
  const [owner, setOwner] = useState(record?.owner ?? '')
 const [category, setCategory] = useState<Category>(
  record?.category === 'hardware' ||
    record?.category === 'software' ||
    record?.category === 'access' ||
    record?.category === 'other'
    ? record.category
    : 'hardware',
)
  const [errors, setErrors] = useState<string[]>([])

  function handleSubmit(event: React.FormEvent<HTMLFormElement>) {
    event.preventDefault()

    const newErrors: string[] = []
    const cleanTitle = title.trim()
    const cleanOwner = owner.trim()
    const cleanDescription = description.trim()

    if (cleanTitle.length < 3 || cleanTitle.length > 120) {
      newErrors.push('Title must be between 3 and 120 characters.')
    }

    if (cleanOwner.length < 1 || cleanOwner.length > 80) {
      newErrors.push('Owner must be between 1 and 80 characters.')
    }

    if (cleanDescription.length > 2000) {
      newErrors.push('Description must not exceed 2000 characters.')
    }

    if (newErrors.length > 0) {
      setErrors(newErrors)
      return
    }

    setErrors([])

    onSave({
      title: cleanTitle,
      description: cleanDescription,
      owner: cleanOwner,
      category,
    })
  }

  return (
    <section>
      <h2>{record ? 'Edit Record' : 'Create New Record'}</h2>

      <form onSubmit={handleSubmit}>
        <label htmlFor="title">Title</label>
        <input
          id="title"
          value={title}
          onChange={(event) => setTitle(event.target.value)}
        />

        <label htmlFor="description">Description</label>
        <textarea
          id="description"
          value={description}
          onChange={(event) => setDescription(event.target.value)}
        />

        <label htmlFor="owner">Owner</label>
        <input
          id="owner"
          value={owner}
          onChange={(event) => setOwner(event.target.value)}
        />

        <label htmlFor="category">Category</label>
        <select
          id="category"
          value={category}
          onChange={(event) => setCategory(event.target.value as Category)}
        >
          <option value="hardware">Hardware</option>
          <option value="software">Software</option>
          <option value="access">Access</option>
          <option value="other">Other</option>
        </select>

        {errors.length > 0 && (
          <ul role="alert">
            {errors.map((error) => (
              <li key={error}>{error}</li>
            ))}
          </ul>
        )}

        <button type="submit">Save Record</button>
        <button type="button" onClick={onCancel}>Cancel</button>
      </form>
    </section>
  )
}

export default RecordForm
