import PagePlaceholder from '../../components/PagePlaceholder.jsx';
import questsIcon from '../../assets/icons/navigation/quests.webp';

export default function QuestsPage() {
  return (
    <PagePlaceholder game title="Quests" icon={questsIcon}>
      <p>Your quests will be displayed here.</p>
    </PagePlaceholder>
  );
}
