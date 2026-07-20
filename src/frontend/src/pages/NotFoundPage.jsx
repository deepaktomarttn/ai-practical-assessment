import { Link } from 'react-router-dom';

function NotFoundPage() {
  return (
    <section className="page">
      <h1>Page Not Found</h1>
      <p>The page you are looking for does not exist.</p>
      <Link to="/dashboard">Back to Dashboard</Link>
    </section>
  );
}

export default NotFoundPage;
