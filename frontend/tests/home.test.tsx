import { render, screen } from '@testing-library/react'
import { expect, test } from 'vitest'

import { Home } from '#/routes/index'

test('the landing page names the product in its heading', () => {
  render(<Home />)

  expect(screen.getByRole('heading', { name: 'EduSpace' })).toBeVisible()
})
