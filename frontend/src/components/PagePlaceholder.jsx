import PageHeader from './PageHeader.jsx';

export default function PagePlaceholder({ title, icon, children, game = false }) {
  return (
    <section className="page">
      <PageHeader title={title} icon={icon} showLocation={game} />
      <div className="panel">{children}</div>
    </section>
  );
}
