import { Link } from 'react-router';
import PagePlaceholder from '../../components/PagePlaceholder.jsx';

export default function NotFoundPage() {
  return (
    <PagePlaceholder title="404 — Page not found">
      <p>This page does not exist.</p>
      <Link className="button" to="/home">Back to home</Link>
    </PagePlaceholder>
  );
}
