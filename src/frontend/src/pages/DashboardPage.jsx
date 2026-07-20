import PageHeader from '../components/layout/PageHeader';

function DashboardPage() {
  return (
    <section className="page">
      <PageHeader
        title="Dashboard"
        description="Overview of support ticket activity will appear here."
      />
      <div className="placeholder-card">
        <p>Ticket summary and recent activity placeholders.</p>
      </div>
    </section>
  );
}

export default DashboardPage;
