
export type Category =
  | 'hardware'
  | 'software'
  | 'access'
  | 'other'

export type RecordStatus =
  | 'new'
  | 'in_review'
  | 'approved'
  | 'fulfilled'
  | 'rejected'

export interface Record {
  id: number
  title: string
  description: string
  owner: string
  category: Category
  status: RecordStatus
  created_at: string
  updated_at: string
}

export interface RecordListResponse {
  items: Record[]
  total: number
  limit: number
  offset: number
}

export interface ApiError {
  error: {
    code: string
    message: string
    details: {
      field: string
      issue: string
    }[]
  }
}
