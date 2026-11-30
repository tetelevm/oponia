import PagePlaceholder from '../../components/PagePlaceholder.jsx';
import characterIcon from '../../assets/icons/navigation/character.webp';

export default function CharacterPage() {
  return (
    <PagePlaceholder title="Character" icon={characterIcon}>
      <p>Your character details will be displayed here.</p>
    </PagePlaceholder>
  );
}
