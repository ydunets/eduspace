import type { JSX } from 'react'

import { createFileRoute } from '@tanstack/react-router'

export const Route = createFileRoute('/')({ component: Home })

export function Home(): JSX.Element {
  return (
    <main>
      <h1>EduSpace</h1>
      <p>
        A source-grounded study system for people preparing for software
        engineering roles.
      </p>
    </main>
  )
}
