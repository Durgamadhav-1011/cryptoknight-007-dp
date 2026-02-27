import { useEffect, useState } from 'react'
import api from './api'

const defaultDenominations = { 10: 0, 20: 0, 50: 0, 100: 0, 200: 0, 500: 0, 2000: 0 }

function Login({ onLogin }) {
  const [form, setForm] = useState({ username: '', password: '', role: 'owner' })

  const submit = async (e) => {
    e.preventDefault()
    const { data } = await api.post('/login/', { username: form.username, password: form.password })
    if (data.role !== form.role) {
      alert('Role mismatch. Select the matching login type.')
      return
    }
    onLogin(data)
  }

  return (
    <section className="card">
      <h1>Rider Performance & Cash Tracker</h1>
      <p>Login as Owner, Admin, or Rider</p>
      <form onSubmit={submit} className="grid">
        <select value={form.role} onChange={(e) => setForm({ ...form, role: e.target.value })}>
          <option value="owner">Owner</option>
          <option value="admin">Admin</option>
          <option value="rider">Rider</option>
        </select>
        <input placeholder="Username" value={form.username} onChange={(e) => setForm({ ...form, username: e.target.value })} required />
        <input type="password" placeholder="Password" value={form.password} onChange={(e) => setForm({ ...form, password: e.target.value })} required />
        <button type="submit">Sign In</button>
      </form>
      <small>Seed test users first: POST /api/seed</small>
    </section>
  )
}

function RiderEntryForm({ user }) {
  const [dcs, setDcs] = useState([])
  const [riders, setRiders] = useState([])
  const [form, setForm] = useState({
    dc: user.assigned_dc || 'DAV',
    rider_name: user.username,
    rider_username: user.username,
    entry_date: new Date().toISOString().slice(0, 10),
    total_ofd: 0,
    successful_deliveries: 0,
    total_pickup_assigned: 0,
    successful_pickups: 0,
    total_cash_collection: 0,
    total_cod_deposit: 0,
    total_upi_amount: 0,
    denomination_breakdown: defaultDenominations,
  })

  useEffect(() => {
    api.get('/dcs/').then((res) => setDcs(res.data))
  }, [])

  useEffect(() => {
    api.get(`/riders/?dc=${form.dc}`).then((res) => setRiders(res.data))
  }, [form.dc])

  const deliveryPct = form.total_ofd > 0 ? ((form.successful_deliveries / form.total_ofd) * 100).toFixed(2) : '0.00'
  const pickupPct = form.total_pickup_assigned > 0 ? ((form.successful_pickups / form.total_pickup_assigned) * 100).toFixed(2) : '0.00'

  const submit = async (e) => {
    e.preventDefault()
    await api.post('/entries/', form)
    alert('Entry submitted for admin verification.')
  }

  return (
    <section className="card">
      <h2>Rider Entry Form</h2>
      <form onSubmit={submit} className="grid">
        <label>Distribution Center</label>
        <select value={form.dc} onChange={(e) => setForm({ ...form, dc: e.target.value })}>
          {dcs.map((dc) => <option key={dc}>{dc}</option>)}
        </select>

        <label>Rider</label>
        <select value={form.rider_username} onChange={(e) => {
          const selected = riders.find((r) => r.username === e.target.value)
          setForm({ ...form, rider_username: e.target.value, rider_name: selected?.username || e.target.value })
        }}>
          {riders.map((r) => <option key={r.username}>{r.username}</option>)}
        </select>

        <label>Date</label>
        <input type="date" value={form.entry_date} onChange={(e) => setForm({ ...form, entry_date: e.target.value })} />

        <input type="number" placeholder="Total OFD" onChange={(e) => setForm({ ...form, total_ofd: Number(e.target.value) })} />
        <input type="number" placeholder="Successful Deliveries" onChange={(e) => setForm({ ...form, successful_deliveries: Number(e.target.value) })} />
        <div>Delivery Success %: {deliveryPct}</div>

        <input type="number" placeholder="Total Pickup Assigned" onChange={(e) => setForm({ ...form, total_pickup_assigned: Number(e.target.value) })} />
        <input type="number" placeholder="Successful Pickups" onChange={(e) => setForm({ ...form, successful_pickups: Number(e.target.value) })} />
        <div>Pickup Success %: {pickupPct}</div>

        <input type="number" placeholder="Total Cash Collection" onChange={(e) => setForm({ ...form, total_cash_collection: Number(e.target.value) })} />
        <input type="number" placeholder="Total COD Deposit" onChange={(e) => setForm({ ...form, total_cod_deposit: Number(e.target.value) })} />
        <input type="number" placeholder="Total UPI Amount" onChange={(e) => setForm({ ...form, total_upi_amount: Number(e.target.value) })} />

        <h3>COD Denomination Breakdown</h3>
        {Object.keys(defaultDenominations).map((den) => (
          <input key={den} type="number" placeholder={`₹${den} notes`} onChange={(e) => setForm({
            ...form,
            denomination_breakdown: { ...form.denomination_breakdown, [den]: Number(e.target.value) },
          })} />
        ))}

        <button type="submit">Submit Entry</button>
      </form>
    </section>
  )
}

function AdminPanel({ user }) {
  const [entries, setEntries] = useState([])

  const load = async () => {
    const { data } = await api.get(`/entries/list/?dc=${user.assigned_dc}`)
    setEntries(data)
  }

  useEffect(() => { load() }, [])

  const verify = async (id) => {
    await api.post(`/entries/${id}/verify/`, { admin_username: user.username })
    load()
  }

  return (
    <section className="card">
      <h2>Admin - {user.assigned_dc} Entries</h2>
      {entries.map((e) => (
        <div key={e.id} className="row">
          <span>{e.entry_date} | {e.rider_username} | Del {e.delivery_success_pct}% | Pick {e.pickup_success_pct}%</span>
          <button disabled={e.verified} onClick={() => verify(e.id)}>{e.verified ? 'Verified' : 'Verify'}</button>
        </div>
      ))}
    </section>
  )
}

function OwnerDashboard({ user }) {
  const [dashboard, setDashboard] = useState({ dc_summary: {}, monthly_totals: {} })

  useEffect(() => {
    api.get(`/dashboard/?username=${user.username}`).then((res) => setDashboard(res.data))
  }, [user.username])

  return (
    <section className="card">
      <h2>Owner Dashboard</h2>
      <h3>DC Summary</h3>
      {Object.entries(dashboard.dc_summary).map(([dc, s]) => (
        <div key={dc} className="row">
          <strong>{dc}</strong>
          <span>Delivery {s.delivery_success_pct}% | Pickup {s.pickup_success_pct}% | Cash ₹{s.cash_total} | UPI ₹{s.upi_total}</span>
        </div>
      ))}
      <h3>Monthly Totals</h3>
      {Object.entries(dashboard.monthly_totals).map(([month, m]) => (
        <div key={month} className="row">
          <strong>{month}</strong>
          <span>OFD {m.ofd}, Deliveries {m.deliveries}, Pickup {m.pickup_success}/{m.pickup_assigned}, Cash ₹{m.cash}, UPI ₹{m.upi}</span>
        </div>
      ))}
    </section>
  )
}

export default function App() {
  const [user, setUser] = useState(null)

  return (
    <main>
      {!user && <Login onLogin={setUser} />}
      {user?.role === 'rider' && <RiderEntryForm user={user} />}
      {user?.role === 'admin' && <AdminPanel user={user} />}
      {user?.role === 'owner' && <OwnerDashboard user={user} />}
    </main>
  )
}
