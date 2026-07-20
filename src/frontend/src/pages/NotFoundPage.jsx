import PageContainer from '../components/layout/PageContainer';
import PageHeader from '../components/layout/PageHeader';
import { Button, EmptyState } from '../components/ui';
import { ROUTES } from '../routes/routes';

function NotFoundPage() {
  return (
    <PageContainer>
      <PageHeader
        title="Page Not Found"
        description="The page you are looking for does not exist."
      />
      <div className="page-container__body">
        <EmptyState
          panel
          title="Page not found"
          message="Check the URL or return to the dashboard."
          action={
            <Button to={ROUTES.DASHBOARD} variant="primary">
              Back to Dashboard
            </Button>
          }
        />
      </div>
    </PageContainer>
  );
}

export default NotFoundPage;
