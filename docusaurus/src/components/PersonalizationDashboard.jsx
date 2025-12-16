/**
 * Personalization Dashboard Component for Claude Code Robot Brain
 *
 * This component provides a user interface for personalization features
 * including theme selection, language preferences, and robot configuration.
 *
 * Academic Focus: This implementation follows Q-Level standards with emphasis on
 * user experience, accessibility, and integration with robotics systems.
 */

import React, { useState } from 'react';
import { useAuth } from './AuthProvider';

const PersonalizationDashboard = () => {
  const { personalization, updatePersonalization, updateRobotPreference, updateTheme, updateLanguage } = useAuth();
  const [activeTab, setActiveTab] = useState('appearance');

  const handleThemeChange = (theme) => {
    updateTheme(theme);
  };

  const handleLanguageChange = (language) => {
    updateLanguage(language);
  };

  const handleRobotPreferenceChange = (preference, value) => {
    updateRobotPreference(preference, value);
  };

  const renderAppearanceSettings = () => (
    <div className="settings-section">
      <h3>Appearance</h3>
      <div className="setting-item">
        <label>Theme</label>
        <div className="theme-selector">
          <button
            className={`theme-btn ${personalization.theme === 'light' ? 'active' : ''}`}
            onClick={() => handleThemeChange('light')}
          >
            Light
          </button>
          <button
            className={`theme-btn ${personalization.theme === 'dark' ? 'active' : ''}`}
            onClick={() => handleThemeChange('dark')}
          >
            Dark
          </button>
          <button
            className={`theme-btn ${personalization.theme === 'auto' ? 'active' : ''}`}
            onClick={() => handleThemeChange('auto')}
          >
            Auto
          </button>
        </div>
      </div>

      <div className="setting-item">
        <label>Language</label>
        <select
          value={personalization.language}
          onChange={(e) => handleLanguageChange(e.target.value)}
        >
          <option value="en">English</option>
          <option value="ur">Urdu</option>
          <option value="es">Spanish</option>
          <option value="fr">French</option>
          <option value="de">German</option>
        </select>
      </div>
    </div>
  );

  const renderRobotSettings = () => (
    <div className="settings-section">
      <h3>Robot Preferences</h3>

      <div className="setting-item">
        <label>VSLAM Sensitivity</label>
        <div className="radio-group">
          <label>
            <input
              type="radio"
              name="vslamSensitivity"
              value="low"
              checked={personalization.robotPreferences.vslamSensitivity === 'low'}
              onChange={(e) => handleRobotPreferenceChange('vslamSensitivity', e.target.value)}
            />
            Low
          </label>
          <label>
            <input
              type="radio"
              name="vslamSensitivity"
              value="medium"
              checked={personalization.robotPreferences.vslamSensitivity === 'medium'}
              onChange={(e) => handleRobotPreferenceChange('vslamSensitivity', e.target.value)}
            />
            Medium
          </label>
          <label>
            <input
              type="radio"
              name="vslamSensitivity"
              value="high"
              checked={personalization.robotPreferences.vslamSensitivity === 'high'}
              onChange={(e) => handleRobotPreferenceChange('vslamSensitivity', e.target.value)}
            />
            High
          </label>
        </div>
      </div>

      <div className="setting-item">
        <label>Manipulation Precision</label>
        <div className="radio-group">
          <label>
            <input
              type="radio"
              name="manipulationPrecision"
              value="standard"
              checked={personalization.robotPreferences.manipulationPrecision === 'standard'}
              onChange={(e) => handleRobotPreferenceChange('manipulationPrecision', e.target.value)}
            />
            Standard
          </label>
          <label>
            <input
              type="radio"
              name="manipulationPrecision"
              value="high"
              checked={personalization.robotPreferences.manipulationPrecision === 'high'}
              onChange={(e) => handleRobotPreferenceChange('manipulationPrecision', e.target.value)}
            />
            High
          </label>
          <label>
            <input
              type="radio"
              name="manipulationPrecision"
              value="extreme"
              checked={personalization.robotPreferences.manipulationPrecision === 'extreme'}
              onChange={(e) => handleRobotPreferenceChange('manipulationPrecision', e.target.value)}
            />
            Extreme
          </label>
        </div>
      </div>

      <div className="setting-item">
        <label>Notification Level</label>
        <select
          value={personalization.robotPreferences.notificationLevel}
          onChange={(e) => handleRobotPreferenceChange('notificationLevel', e.target.value)}
        >
          <option value="none">No Notifications</option>
          <option value="errors">Errors Only</option>
          <option value="important">Important Only</option>
          <option value="all">All Notifications</option>
        </select>
      </div>
    </div>
  );

  const renderDashboardLayout = () => (
    <div className="settings-section">
      <h3>Dashboard Layout</h3>
      <div className="setting-item">
        <label>Layout Preference</label>
        <select
          value={personalization.dashboardLayout}
          onChange={(e) => updatePersonalization({
            ...personalization,
            dashboardLayout: e.target.value
          })}
        >
          <option value="default">Default Layout</option>
          <option value="compact">Compact Layout</option>
          <option value="wide">Wide Layout</option>
          <option value="dashboard">Dashboard Layout</option>
        </select>
      </div>
    </div>
  );

  return (
    <div className="personalization-dashboard">
      <div className="dashboard-header">
        <h2>Personalization Settings</h2>
        <p>Customize your Claude Code Robot Brain experience</p>
      </div>

      <div className="tabs">
        <button
          className={activeTab === 'appearance' ? 'active' : ''}
          onClick={() => setActiveTab('appearance')}
        >
          Appearance
        </button>
        <button
          className={activeTab === 'robot' ? 'active' : ''}
          onClick={() => setActiveTab('robot')}
        >
          Robot Settings
        </button>
        <button
          className={activeTab === 'layout' ? 'active' : ''}
          onClick={() => setActiveTab('layout')}
        >
          Dashboard
        </button>
      </div>

      <div className="tab-content">
        {activeTab === 'appearance' && renderAppearanceSettings()}
        {activeTab === 'robot' && renderRobotSettings()}
        {activeTab === 'layout' && renderDashboardLayout()}
      </div>
    </div>
  );
};

export default PersonalizationDashboard;