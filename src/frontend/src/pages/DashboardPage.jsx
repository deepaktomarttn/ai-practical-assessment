import PageContainer from '../components/layout/PageContainer';
import PageHeader from '../components/layout/PageHeader';

function DashboardPage() {
  return (
    <PageContainer>
      <PageHeader
        title="Dashboard"
        description="Overview of support ticket activity will appear here."
      />
      <div className="page-container__body">
        <div className="placeholder-card">
          <p>Ticket summary and recent activity placeholders.</p>
        </div>
      </div>
    </PageContainer>
  );
}

export default DashboardPage;
