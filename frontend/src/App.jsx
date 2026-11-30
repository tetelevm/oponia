import { useState } from 'react';
import { Route, Routes } from 'react-router';
import AppLayout from './components/AppLayout.jsx';
import HomePage from './pages/site/HomePage.jsx';
import RegisterPage from './pages/site/RegisterPage.jsx';
import NotFoundPage from './pages/site/NotFoundPage.jsx';
import AboutPage from './pages/site/AboutPage.jsx';
import GameHomePage from './pages/game/GameHomePage.jsx';
import CharacterPage from './pages/game/CharacterPage.jsx';
import ShopPage, { ShopSectionPage } from './pages/game/ShopPage.jsx';
import EnemiesPage from './pages/game/EnemiesPage.jsx';
import BattlePage from './pages/game/BattlePage.jsx';
import BattleResultsPage from './pages/game/BattleResultsPage.jsx';
import BankPage from './pages/game/BankPage.jsx';
import EquipmentPage, { EquipmentSectionPage } from './pages/game/EquipmentPage.jsx';
import QuestsPage from './pages/game/QuestsPage.jsx';
import { previewCharacter, previewLocation } from './data/previewGame.js';
import { getPreviewInventoryItems } from './data/previewShop.js';

export default function App({
  character = previewCharacter,
  location = previewLocation,
}) {
  const [inventory, setInventory] = useState(getPreviewInventoryItems);

  function toggleEquipped(id) {
    setInventory(items => items.map(item => item.id === id
      ? { ...item, equipped: !item.equipped }
      : item));
  }

  return (
    <Routes>
      <Route element={<AppLayout />}>
        <Route path="home" element={<HomePage />} />
        <Route path="register" element={<RegisterPage />} />
        <Route path="about" element={<AboutPage />} />
        <Route path="*" element={<NotFoundPage />} />
      </Route>
      <Route element={<AppLayout character={character} location={location} />}>
        <Route index element={<GameHomePage location={location} />} />
        <Route path="character" element={<CharacterPage character={character} />} />
        <Route path="shop" element={<ShopPage />} />
        <Route
          path="shop/:itemType"
          element={<ShopSectionPage location={location} />}
        />
        <Route path="enemies" element={<EnemiesPage />} />
        <Route path="battle" element={<BattlePage />} />
        <Route path="results" element={<BattleResultsPage />} />
        <Route path="bank" element={<BankPage />} />
        <Route path="equipment" element={<EquipmentPage />} />
        <Route
          path="equipment/:itemType"
          element={(
            <EquipmentSectionPage
              inventory={inventory}
              onToggleEquipped={toggleEquipped}
            />
          )}
        />
        <Route path="quests" element={<QuestsPage />} />
      </Route>
    </Routes>
  );
}
