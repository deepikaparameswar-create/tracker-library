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

const wait = () =>
  new Promise<void>((resolve) => setTimeout(resolve, 300))

const transitions: Record<RecordStatus, RecordStatus[]> = {
  new: ['in_review'],
  in_review: ['approved', 'rejected'],
  approved: ['fulfilled'],
  fulfilled: [],
  rejected: [],
}

export async function getRecords(
  params: URLSearchParams,
): Promise<RecordListResponse> {
  await wait()

  let result = [...records]

  const status = params.get('status')
  const category = params.get('category')
  const q = params.get('q')?.trim().toLowerCase() ?? ''
  const sort = params.get('sort') ?? '-id'
  const limit = Number(params.get('limit') ?? 20)
  const offset = Number(params.get('offset') ?? 0)

  if (status) result = result.filter((r) => r.status === status)
  if (category) result = result.filter((r) => r.category === category)

  if (q) {
    result = result.filter(
      (r) =>
        r.title.toLowerCase().includes(q) ||
        r.description.toLowerCase().includes(q),
    )
  }

  result.sort((a, b) => {
    switch (sort) {
      case 'id': return a.id - b.id
      case 'created_at': return a.created_at.localeCompare(b.created_at)
      case '-created_at': return b.created_at.localeCompare(a.created_at)
      case 'title': return a.title.localeCompare(b.title)
      case '-title': return b.title.localeCompare(a.title)
      default: return b.id - a.id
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

export async function getRecordById(
  id: number,
): Promise<TrackerRecord> {
  await wait()
  const record = records.find((r) => r.id === id)

  if (!record) throw new Error('not_found')

  return { ...record }
}

export async function createRecord(data: {
  title: string
  description: string
  owner: string
  category: Category
}): Promise<TrackerRecord> {
  await wait()

  const now = new Date().toISOString()

  const record: TrackerRecord = {
    ...data,
    id: nextId++,
    status: 'new',
    created_at: now,
    updated_at: now,
  }

  records.push(record)
  return { ...record }
}

export async function updateRecord(
  id: number,
  data: Partial<Pick<TrackerRecord, 'title' | 'description' | 'owner' | 'category'>>,
): Promise<TrackerRecord> {
  await wait()

  const record = records.find((r) => r.id === id)

  if (!record) throw new Error('not_found')

  Object.assign(record, data)
  record.updated_at = new Date().toISOString()

  return { ...record }
}

export async function transitionRecord(
  id: number,
  status: RecordStatus,
): Promise<TrackerRecord> {
  await wait()

  const record = records.find((r) => r.id === id)

  if (!record) throw new Error('not_found')

  if (!transitions[record.status as RecordStatus]?.includes(status)) {
    throw new Error('illegal_transition')
  }

  record.status = status
  record.updated_at = new Date().toISOString()

  return { ...record }
}