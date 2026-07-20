import { Link } from 'react-router-dom';
import PageHeader from '../components/layout/PageHeader';
import { ROUTES } from '../routes/routes';

function NotFoundPage() {
  return (
    <section className="page">
      <PageHeader
        title="Page Not Found"
        description="The page you are looking for does not exist."
      />
      <Link to={ROUTES.DASHBOARD} className="btn btn--primary">
        Back to Dashboard
      </Link>
    </section>
  );
}

export default NotFoundPage;
