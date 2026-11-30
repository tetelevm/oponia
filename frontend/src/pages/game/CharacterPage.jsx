import Stats from '../../components/Stats.jsx';
import characterIcon from '../../assets/icons/navigation/character.webp';
import levelIcon from '../../assets/icons/stats/level.webp';
import experienceIcon from '../../assets/icons/stats/experience.webp';
import fameIcon from '../../assets/icons/stats/fame.webp';
import rankIcon from '../../assets/icons/stats/rank.webp';
import '../../styles/character.css';

export default function CharacterPage({ character }) {
  const experience = character.experience ?? 0;
  const nextLevelExperience = character.next_level_experience ?? 0;
  const experiencePercent = nextLevelExperience > 0
    ? Math.round(experience / nextLevelExperience * 100)
    : 0;

  return (
    <section className="page">
      <h1 className="page-title">
        <img src={characterIcon} alt="" width="32" height="32" />
        <span>Character</span>
      </h1>
      <div className="panel">
        <div className="character-profile">
          <div className="character-identity">
            <strong className="character-profile-stat" title="Level">
              <img src={levelIcon} alt="Level" width="24" height="24" />
              <span>{character.level}</span>
            </strong>
            <strong className="character-profile-name">
              {character.nickname}
            </strong>
            <span className="character-profile-stat character-rank" title="Rank">
              <img src={rankIcon} alt="Rank" width="24" height="24" />
              <span>Hero</span>
            </span>
          </div>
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
            <tr>
              <th scope="row">Fame</th>
              <td>
                <span className="stats-value">
                  <img src={fameIcon} alt="" width="24" height="24" />
                  <span>{character.fame ?? 0}</span>
                </span>
              </td>
            </tr>
          </tbody>
        </table>
        <Stats stats={character} level={character.level} />
      </div>
    </section>
  );
}
