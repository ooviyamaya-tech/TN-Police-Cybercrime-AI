import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Link2, Network, Share2, Waypoints } from 'lucide-react'
import { api } from '../api'
import ConnectionGraph from '../components/ConnectionGraph'
import { EmptyState, StatCard } from '../components/Common'
import { useLanguage } from '../context/LanguageContext'
import { useToast } from '../context/ToastContext'

export default function Connections() {
  const { t } = useLanguage()
  const { notify } = useToast()
  const [graph, setGraph] = useState(null)
  const [conn, setConn] = useState(null)
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    Promise.all([api.graph(), api.connections()])
      .then(([g, c]) => { setGraph(g); setConn(c) })
      .catch((e) => notify(e.message, 'error'))
      .finally(() => setLoading(false))
  }, [])

  if (loading) return <div className="card"><div className="empty">Building NetworkX connection map...</div></div>

  return (
    <div>
      <div className="page-head">
        <div><h1>{t('networkTitle')}</h1><p>{t('networkDesc')}</p></div>
        <span className="badge badge-info">Powered by NetworkX</span>
      </div>

      <div className="grid stats-grid" style={{ gridTemplateColumns: 'repeat(4, minmax(0,1fr))' }}>
        <StatCard label="Graph Nodes" value={conn?.stats.total_nodes ?? 0} foot="Cases, phones, UPI, accounts" icon={Waypoints} color="#2563eb" bg="#eff6ff" />
        <StatCard label={t('clusters')} value={conn?.stats.fraud_clusters ?? 0} foot="Multi-case connected components" icon={Network} color="#a78bfa" bg="#ede9fe" />
        <StatCard label={t('strongLinks')} value={(conn?.connections || []).filter((c) => c.strength === 'Strong').length} foot="2+ shared indicators" icon={Link2} color="#ef4444" bg="#fee2e2" />
        <StatCard label={t('linkedPairs')} value={conn?.stats.linked_case_pairs ?? 0} foot="Correlated case pairs" icon={Share2} color="#10b981" bg="#d1fae5" />
      </div>

      <div className="card" style={{ marginBottom: 18 }}>
        <div className="card-head"><h2><Network size={17} /> Fraud Network Visualisation</h2><span className="badge badge-purple">{graph?.stats.total_edges || 0} edges</span></div>
        <div className="card-body"><ConnectionGraph graph={graph} /></div>
      </div>

      <div className="grid two-col">
        <div className="card">
          <div className="card-head"><h2><Link2 size={17} /> Shared Indicator Case Links</h2></div>
          {!conn?.connections?.length ? <EmptyState icon={Link2} title="No links yet" text="Register complaints with shared phone, UPI or account numbers." /> : (
            <div className="table-wrap">
              <table className="data-table">
                <thead><tr><th>Case A</th><th>Case B</th><th>Shared Indicators</th><th>Strength</th></tr></thead>
                <tbody>
                  {conn.connections.map((c, i) => (
                    <tr key={i}>
                      <td><Link to={`/complaints/${c.case_a}`} className="case-link">{c.case_a}</Link></td>
                      <td><Link to={`/complaints/${c.case_b}`} className="case-link">{c.case_b}</Link></td>
                      <td style={{ display: 'flex', flexWrap: 'wrap', gap: 4 }}>
                        {c.shared_indicators.map((s) => <span className="badge badge-info mono" key={s}>{s}</span>)}
                      </td>
                      <td><span className={`badge badge-${c.strength === 'Strong' ? 'High' : 'Medium'}`}>{c.strength} ({c.shared_count})</span></td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          )}
        </div>

        <div className="card">
          <div className="card-head"><h2><Network size={17} /> Detected Fraud Clusters</h2></div>
          <div className="card-body">
            {!conn?.clusters?.length ? <p style={{ color: '#64748b', fontSize: 13 }}>No multi-case clusters detected.</p> : conn.clusters.map((cl) => (
              <div className="linked-item" key={cl.cluster_id}>
                <div className="linked-top">
                  <strong style={{ color: '#0b213f' }}>{cl.cluster_id}</strong>
                  <span className="badge badge-High">{cl.case_count} cases · {cl.node_count} nodes</span>
                </div>
                <div style={{ display: 'flex', flexWrap: 'wrap', gap: 5, marginTop: 9 }}>
                  {cl.case_ids.map((cid) => <Link key={cid} to={`/complaints/${cid}`} className="badge badge-info mono">{cid}</Link>)}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  )
}
