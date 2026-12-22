
import { describe, it, expect } from 'vitest'
import { render, screen } from '@testing-library/react'
import { MemoryRouter } from 'react-router-dom'
import NotFound from '../pages/NotFound'

describe('NotFound Component', () => {
  it('displays Page not found heading', () => {
    render(
      <MemoryRouter>
        <NotFound />
      </MemoryRouter>,
    )

    expect(
      screen.getByRole('heading', { name: 'Page not found' }),
    ).toBeInTheDocument()
  })

  it('displays link to records page', () => {
    render(
      <MemoryRouter>
        <NotFound />
      </MemoryRouter>,
    )

    const link = screen.getByRole('link', { name: 'Back to records' })

    expect(link).toBeInTheDocument()
    expect(link).toHaveAttribute('href', '/records')
  })
})
