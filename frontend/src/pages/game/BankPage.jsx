import PageHeader from '../../components/PageHeader.jsx';
import bankIcon from '../../assets/icons/navigation/bank.webp';
import shopIcon from '../../assets/icons/navigation/shop.webp';

export default function BankPage() {
  return (
    <section className="page">
      <PageHeader
        title="Bank"
        icon={bankIcon}
        links={[{ to: '/shop', label: 'Shop', icon: shopIcon }]}
      />
      <div className="panel">
        <p>The bank will be added here.</p>
      </div>
    </section>
  );
}
