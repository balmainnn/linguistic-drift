import { useState } from 'react'
import { Layout, type PageId } from './components/Layout'
import { DatasetExplorerPage } from './pages/DatasetExplorerPage'
import { ForensicSandboxPage } from './pages/ForensicSandboxPage'
import { MethodologyPage } from './pages/MethodologyPage'
import { OverviewPage } from './pages/OverviewPage'
import { PaperReplicationPage } from './pages/PaperReplicationPage'
import { StyleDriftExplorerPage } from './pages/StyleDriftExplorerPage'

export function App() {
  const [page, setPage] = useState<PageId>('overview')

  return (
    <Layout activePage={page} onNavigate={setPage}>
      {page === 'overview' && <OverviewPage />}
      {page === 'replication' && <PaperReplicationPage />}
      {page === 'explorer' && <StyleDriftExplorerPage />}
      {page === 'sandbox' && <ForensicSandboxPage />}
      {page === 'methodology' && <MethodologyPage />}
      {page === 'dataset' && <DatasetExplorerPage />}
    </Layout>
  )
}

export default App
