import './globals.css'
import type { ReactNode } from 'react'

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <body>
        <main style={{ maxWidth: 1200, margin: '0 auto', padding: 24 }}>{children}</main>
      </body>
    </html>
  )
}
