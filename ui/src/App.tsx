import { Route, Switch } from 'wouter';
import { AppShell } from '@/components/AppShell';
import Dashboard from '@/pages/Dashboard';
import SubmitClaim from '@/pages/SubmitClaim';
import ResultPage from '@/pages/ResultPage';
import History from '@/pages/History';
import DocumentUpload from '@/pages/DocumentUpload';
import { EmptyState } from '@/components/ui';
import { SearchX } from 'lucide-react';

export default function App() {
  return (
    <AppShell>
      <Switch>
        <Route path="/" component={Dashboard} />
        <Route path="/submit" component={SubmitClaim} />
        <Route path="/result/:submissionId/:claimId?" component={ResultPage} />
        <Route path="/history" component={History} />
        <Route path="/documents" component={DocumentUpload} />
        <Route>
          <EmptyState
            icon={SearchX}
            title="Page not found"
            description="The page you are looking for does not exist."
          />
        </Route>
      </Switch>
    </AppShell>
  );
}
