export default function PagePlaceholder({ title, icon, children }) {
  return (
    <section className="page">
      <h1 className="page-title">
        {icon && <img src={icon} alt="" width="32" height="32" />}
        <span>{title}</span>
      </h1>
      <div className="panel">{children}</div>
    </section>
  );
}
