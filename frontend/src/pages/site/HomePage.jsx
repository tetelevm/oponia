import { Link } from 'react-router';
import '../../styles/home.css';

export default function HomePage() {
  return (
    <section className="page">
      <header className="home-branding">
        <img
          className="home-logo"
          src="/logo.webp"
          alt=""
          width="512"
          height="512"
          fetchPriority="high"
        />
        <h1>Oponia</h1>
        <p className="intro">A mostly text-based RPG.</p>
      </header>
      <section className="panel" aria-labelledby="login-title">
        <h2 id="login-title">Log in</h2>
        <p id="login-description">The login form will be added here.</p>
        <div className="actions">
          <button type="button" disabled aria-describedby="login-description">
            Log in
          </button>
          <Link className="button" to="/register">Register</Link>
        </div>
      </section>
    </section>
  );
}
