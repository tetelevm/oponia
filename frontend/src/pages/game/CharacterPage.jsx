import { useOutletContext } from 'react-router';
import CharacterEquipment from '../../components/CharacterEquipment.jsx';
import Stats from '../../components/Stats.jsx';
import PageHeader from '../../components/PageHeader.jsx';
import { LEVEL_EXPERIENCE } from '../../constants/game.js';
import { getRankIcon } from '../../data/rankIcons.js';
import characterImage from '../../assets/tests/character.webp';
import characterIcon from '../../assets/icons/navigation/character.webp';
import equipmentIcon from '../../assets/icons/navigation/equipment.webp';
import levelIcon from '../../assets/icons/stats/level.webp';
import experienceIcon from '../../assets/icons/stats/experience.webp';
import '../../styles/character.css';

export default function CharacterPage() {
  const {
    character_summary: character, experience, stats, image, equipped_items,
  } = useOutletContext();
  const { level } = character;
  const lastLevelExperience = Math.max(...Object.values(LEVEL_EXPERIENCE));
  const previousLevelExperience = LEVEL_EXPERIENCE[level]
    ?? lastLevelExperience;
  const nextLevelExperience = LEVEL_EXPERIENCE[level + 1]
    ?? lastLevelExperience;
  const experiencePercent = nextLevelExperience > previousLevelExperience
    ? Math.round((experience - previousLevelExperience)
      / (nextLevelExperience - previousLevelExperience) * 100)
    : 100;
  const { rank } = character;
  const rankIcon = getRankIcon(rank);

  return (
    <section className="page">
      <PageHeader
        title="Character"
        icon={characterIcon}
        links={[{ to: '/equipment', label: 'Equipment', icon: equipmentIcon }]}
      />
      <div className="panel character-panel">
        <div className="character-columns character-overview">
          <img
            className="character-portrait"
            src={image?.value ?? characterImage}
            alt={character.nickname}
            width="300"
            height="300"
          />
          <div className="character-identity">
            <strong className="character-profile-name">
              {character.nickname}
            </strong>
            {rank && (
              <span className="character-profile-stat character-rank" title="Rank">
                {rankIcon && (
                  <img src={rankIcon} alt="" width="24" height="24" />
                )}
                <span>{rank}</span>
              </span>
            )}
            <strong className="character-profile-stat" title="Level">
              <img src={levelIcon} alt="Level" width="24" height="24" />
              <span>{level}</span>
            </strong>
            <span className="character-profile-stat" title="Experience">
              <img src={experienceIcon} alt="Experience" width="24" height="24" />
              <span>
                {experience} / {nextLevelExperience} ({experiencePercent}%)
              </span>
            </span>
          </div>
        </div>
        <div className="character-columns character-loadout">
          <div className="character-block">
            <CharacterEquipment items={equipped_items} />
          </div>
          <div className="character-block">
            <Stats stats={stats} level={level} />
          </div>
        </div>
      </div>
    </section>
  );
}
