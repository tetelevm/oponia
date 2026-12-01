import Stats from '../../components/Stats.jsx';
import PageHeader from '../../components/PageHeader.jsx';
import { LEVEL_EXPERIENCE } from '../../constants/game.js';
import { getRankIcon } from '../../data/rankIcons.js';
import { getCharacterLevel } from '../../utils/character.js';
import characterIcon from '../../assets/icons/navigation/character.webp';
import equipmentIcon from '../../assets/icons/navigation/equipment.webp';
import levelIcon from '../../assets/icons/stats/level.webp';
import experienceIcon from '../../assets/icons/stats/experience.webp';
import '../../styles/character.css';

export default function CharacterPage({ character }) {
  const experience = character.experience ?? 0;
  const level = getCharacterLevel(character);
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
      <div className="panel">
        <div className="character-profile">
          <strong className="character-profile-name">
            {character.nickname}
          </strong>
          <div className="character-identity">
            <strong className="character-profile-stat" title="Level">
              <img src={levelIcon} alt="Level" width="24" height="24" />
              <span>{level}</span>
            </strong>
            {rank && (
              <span className="character-profile-stat character-rank" title="Rank">
                {rankIcon && (
                  <img src={rankIcon} alt="" width="24" height="24" />
                )}
                <span>{rank}</span>
              </span>
            )}
          </div>
          <table className="stats character-progress">
            <tbody>
              <tr>
                <th scope="row">Experience</th>
                <td>
                  <span className="stats-value">
                    <img src={experienceIcon} alt="" width="24" height="24" />
                    <span>
                      {experience} / {nextLevelExperience} ({experiencePercent}%)
                    </span>
                  </span>
                </td>
              </tr>
            </tbody>
          </table>
          {character.image && (
            <img
              className="character-portrait"
              src={character.image}
              alt={character.nickname}
              width="300"
              height="300"
            />
          )}
        </div>
        <Stats stats={character} level={level} />
      </div>
    </section>
  );
}
