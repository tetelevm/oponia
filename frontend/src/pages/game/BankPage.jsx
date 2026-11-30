import PageNavigation from '../../components/PageNavigation.jsx';
import bankIcon from '../../assets/icons/navigation/bank.webp';
import shopIcon from '../../assets/icons/navigation/shop.webp';

export default function BankPage() {
  return (
    <section className="page">
      <h1 className="page-title">
        <img src={bankIcon} alt="" width="32" height="32" />
        <span>Bank</span>
      </h1>
      <PageNavigation to="/shop" icon={shopIcon}>Shop</PageNavigation>
      <div className="panel">
        <p>The bank will be added here.</p>
      </div>
    </section>
  );
}
