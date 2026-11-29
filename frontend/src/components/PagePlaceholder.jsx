export default function PagePlaceholder({ title, children }) {
  return (
    <section className="page">
      <h1>{title}</h1>
      <div className="panel">{children}</div>
    </section>
  );
}
