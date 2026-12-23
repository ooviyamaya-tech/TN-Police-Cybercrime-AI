import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowRight, Banknote, Route, Wallet } from 'lucide-react'
import { api } from '../api'
import { BarList, StatCard } from '../components/Common'
import { useLanguage } from '../context/LanguageContext'
import { useToast } from '../context/ToastContext'

export default function Transactions() {
  const { t } = useLanguage()
  const { notify } = useToast()
  const [data, setData] = useState(null)
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState('')

  useEffect(() => {
    api.transactions().then(setData).catch((e) => notify(e.message, 'error')).finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="card"><div className="empty">Tracing suspicious money flows...</div></div>
  const inr = (n) => '₹' + Number(n || 0).toLocaleString('en-IN')
  const rows = (data?.transactions || []).filter((tx) => !filter || JSON.stringify(tx).toLowerCase().includes(filter.toLowerCase()))

  return (
    <div>
      <div className="page-head">
        <div><h1>{t('moneyTitle')}</h1><p>{t('moneyDesc')}</p></div>
        <div className="search-box" style={{ maxWidth: 290 }}>
          <Wallet size={16} />
          <input className="input" placeholder="Search account, ref or reason..." value={filter} onChange={(e) => setFilter(e.target.value)} />
        </div>
      </div>

      <div className="grid three-col" style={{ marginBottom: 18, gridTemplateColumns: 'repeat(3,minmax(0,1fr))' }}>
        <StatCard label="Flagged Transfers" value={data?.transactions?.length || 0} foot="UPI / IMPS / NEFT" icon={Banknote} color="#ef4444" bg="#fee2e2" />
        <StatCard label={t('suspiciousAmount')} value={inr(data?.total_amount)} foot="Aggregated flagged value" icon={Wallet} color="#f59e0b" bg="#fef3c7" />
        <StatCard label="High-Value Mule Hops" value={(data?.transactions || []).filter((x) => x.amount >= 50000).length} foot="Transfers above ₹50,000" icon={Route} color="#2563eb" bg="#eff6ff" />
      </div>

      <div className="grid two-col">
        <div className="card">
          <div className="card-head"><h2><Banknote size={17} /> Flagged Transaction Ledger</h2><span className="badge badge-info">{rows.length} records</span></div>
          <div className="table-wrap">
            <table className="data-table">
              <thead><tr><th>Reference / Time</th><th>From → To</th><th>Amount</th><th>Channel</th><th>Flag Reason &amp; Cases</th></tr></thead>
              <tbody>
                {rows.map((tx) => (
                  <tr key={tx.id}>
                    <td><div className="mono" style={{ fontWeight: 700, color: '#0b213f' }}>{tx.txn_ref}</div><div className="cell-sub">{tx.timestamp?.replace('T', ' ').slice(0, 16)} UTC</div></td>
                    <td>
                      <div className="mono">{tx.from_account}</div>
                      <div style={{ color: '#2563eb', margin: '2px 0' }}><ArrowRight size={13} /></div>
                      <div className="mono" style={{ color: '#b91c1c', fontWeight: 700 }}>{tx.to_account}</div>
                    </td>
                    <td className="mono" style={{ fontWeight: 800, color: '#0b213f' }}>{inr(tx.amount)}</td>
                    <td><span className="badge badge-info">{tx.channel}</span></td>
                    <td>
                      <div style={{ fontSize: 12, color: '#b45309' }}>{tx.flag_reason}</div>
                      <div style={{ display: 'flex', gap: 4, flexWrap: 'wrap', marginTop: 4 }}>
                        {(tx.linked_cases || []).slice(0, 3).map((cid) => <Link key={cid} to={`/complaints/${cid}`} className="badge badge-purple mono">{cid}</Link>)}
                      </div>
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>

        <div className="stack">
          <div className="card">
            <div className="card-head"><h2><Route size={17} /> Top Mule Destinations</h2></div>
            <div className="card-body">
              <BarList items={(data?.top_destinations || []).map((d) => ({ label: d.account, value: d.txn_count, amount: d.received }))} color="linear-gradient(90deg,#f59e0b,#ef4444)" />
              <div style={{ marginTop: 14, fontSize: 11.5, color: '#64748b' }}>Bar length = number of incoming flagged transfers</div>
            </div>
          </div>
          <div className="card">
            <div className="card-head"><h2><Wallet size={17} /> Money Trail Explanation</h2></div>
            <div className="card-body">
              <ul className="bullet-list">
                <li><strong>Layer 1:</strong> Victim UPI debits into collector handles (e.g. ravi.mule99@okaxis, suresh.k@paytm).</li>
                <li><strong>Layer 2:</strong> Aggregation sweeps into mule bank accounts via IMPS / NEFT.</li>
                <li><strong>Layer 3:</strong> Cross-account hops to phishing-linked accounts obscure the money trail.</li>
                <li>Shared destination accounts automatically correlate complaints in the NetworkX graph.</li>
              </ul>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
