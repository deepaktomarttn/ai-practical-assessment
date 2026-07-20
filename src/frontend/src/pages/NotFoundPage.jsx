import { Link } from 'react-router-dom';
import PageContainer from '../components/layout/PageContainer';
import PageHeader from '../components/layout/PageHeader';
import { ROUTES } from '../routes/routes';

function NotFoundPage() {
  return (
    <PageContainer>
      <PageHeader
        title="Page Not Found"
        description="The page you are looking for does not exist."
      />
      <div className="page-container__body">
        <Link to={ROUTES.DASHBOARD} className="btn btn--primary">
          Back to Dashboard
        </Link>
      </div>
    </PageContainer>
  );
}

export default NotFoundPage;
