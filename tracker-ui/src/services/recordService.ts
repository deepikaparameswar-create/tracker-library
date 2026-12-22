
import type {
  Record as TrackerRecord,
  RecordListResponse,
  Category,
  RecordStatus,
} from '../types/record'

let records: TrackerRecord[] = [
  {
    id: 1,
    title: 'Laptop Request',
    description: 'Request for a new laptop',
    owner: 'Deepika',
    category: 'hardware',
    status: 'new',
    created_at: '2026-12-18T09:00:00Z',
    updated_at: '2026-12-18T09:00:00Z',
  },
  {
    id: 2,
    title: 'Software License',
    description: 'Request for software license',
    owner: 'Priya',
    category: 'software',
    status: 'in_review',
    created_at: '2026-12-17T09:00:00Z',
    updated_at: '2026-12-18T10:00:00Z',
  },
  {
    id: 3,
    title: 'Access Request',
    description: 'Request for system access',
    owner: 'Kumar',
    category: 'access',
    status: 'approved',
    created_at: '2026-12-16T09:00:00Z',
    updated_at: '2026-12-17T10:00:00Z',
  },
]

let nextId = 4

type RecordSort =
  | 'id'
  | '-id'
  | 'created_at'
  | '-created_at'
  | 'title'
  | '-title'

interface RecordQuery {
  status?: RecordStatus
  category?: Category
  q?: string
  sort?: RecordSort
  limit?: number
  offset?: number
}

export function getRecords(query: RecordQuery = {}): RecordListResponse {
  const {
    status,
    category,
    q = '',
    sort = '-id',
    limit = 10,
    offset = 0,
  } = query

  let result = [...records]

  if (status) {
    result = result.filter((record) => record.status === status)
  }

  if (category) {
    result = result.filter((record) => record.category === category)
  }

  if (q.trim()) {
    const search = q.trim().toLowerCase()
    result = result.filter(
      (record) =>
        record.title.toLowerCase().includes(search) ||
        record.description.toLowerCase().includes(search),
    )
  }

  result.sort((a, b) => {
    switch (sort) {
      case 'id':
        return a.id - b.id
      case '-id':
        return b.id - a.id
      case 'created_at':
        return a.created_at.localeCompare(b.created_at)
      case '-created_at':
        return b.created_at.localeCompare(a.created_at)
      case 'title':
        return a.title.localeCompare(b.title)
      case '-title':
        return b.title.localeCompare(a.title)
    }
  })

  const total = result.length

  return {
    items: result.slice(offset, offset + limit),
    total,
    limit,
    offset,
  }
}

export function createRecord(
  data: Omit<TrackerRecord, 'id' | 'created_at' | 'updated_at' | 'status'>,
): TrackerRecord {
  const now = new Date().toISOString()

  const newRecord: TrackerRecord = {
    ...data,
    id: nextId++,
    status: 'new',
    created_at: now,
    updated_at: now,
  }

  records.push(newRecord)
  return newRecord
}

export function updateRecord(
  id: number,
  data: Partial<
    Pick<TrackerRecord, 'title' | 'description' | 'owner' | 'category'>
  >,
): TrackerRecord | undefined {
  const record = records.find((item) => item.id === id)

  if (!record) return undefined

  Object.assign(record, data)
  record.updated_at = new Date().toISOString()

  return record
}

export function transitionRecord(
  id: number,
  status: RecordStatus,
): TrackerRecord | undefined {
  const record = records.find((item) => item.id === id)

  if (!record) return undefined

  const transitions: Record<RecordStatus, RecordStatus[]> = {
    new: ['in_review'],
    in_review: ['approved', 'rejected'],
    approved: ['fulfilled'],
    fulfilled: [],
    rejected: [],
  }

 if (!transitions[record.status as RecordStatus]?.includes(status)) {
    return undefined
  }

  record.status = status
  record.updated_at = new Date().toISOString()

  return record
}

export function getRecordById(id: number): TrackerRecord | undefined {
  return records.find((record) => record.id === id)
}

export function validateRecord(data: {
  title: string
  description: string
  owner: string
  category: Category
}): string[] {
  const errors: string[] = []

  if (data.title.trim().length < 3 || data.title.trim().length > 120) {
    errors.push('Title must be between 3 and 120 characters.')
  }

  if (data.description.length > 2000) {
    errors.push('Description must not exceed 2000 characters.')
  }

  if (data.owner.trim().length < 1 || data.owner.trim().length > 80) {
    errors.push('Owner must be between 1 and 80 characters.')
  }

  return errors
}
