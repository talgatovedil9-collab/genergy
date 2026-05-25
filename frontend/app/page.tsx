async function getData(path: string) {
  const res = await fetch(`http://localhost:8000${path}`, { cache: 'no-store' })
  if (!res.ok) return []
  return res.json()
}

export default async function Dashboard() {
  const [inventory, operations] = await Promise.all([getData('/inventory'), getData('/operations')])

  return (
    <div style={{ display: 'grid', gap: 16 }}>
      <h1>Excise Stamp ERP Dashboard</h1>
      <div className="grid">
        <section className="card">
          <h2>Inventory Overview</h2>
          <table>
            <thead><tr><th>Warehouse ID</th><th>Volume ID</th><th>Quantity</th></tr></thead>
            <tbody>
              {inventory.map((r: any, i: number) => <tr key={i}><td>{r.warehouse_id}</td><td>{r.volume_id}</td><td>{r.quantity}</td></tr>)}
            </tbody>
          </table>
        </section>

        <section className="card">
          <h2>Operation History</h2>
          <table>
            <thead><tr><th>Date</th><th>Type</th><th>Volume</th><th>Qty</th></tr></thead>
            <tbody>
              {operations.map((o: any) => <tr key={o.id}><td>{new Date(o.created_at).toLocaleString()}</td><td>{o.op_type}</td><td>{o.volume_id}</td><td>{o.quantity}</td></tr>)}
            </tbody>
          </table>
        </section>
      </div>

      <section className="card">
        <h2>Document Generation API</h2>
        <p>Use backend endpoints:</p>
        <ul>
          <li>POST /documents/template</li>
          <li>POST /documents/generate</li>
          <li>GET /documents/export/docx</li>
          <li>GET /documents/export/pdf</li>
        </ul>
      </section>
    </div>
  )
}
