/**
 * AuthProvider Component for Claude Code Robot Brain
 *
 * This component implements authentication and personalization features
 * using betterauth.com for the Claude Code Robot Brain system.
 *
 * Academic Focus: This implementation follows Q-Level standards with emphasis on
 * secure authentication, user personalization, and integration with robotics systems.
 */

import React, { createContext, useContext, useState, useEffect } from 'react';
import { useBetterAuth } from "better-auth/react";

// Create authentication context
const AuthContext = createContext();

// AuthProvider component
export const AuthProvider = ({ children }) => {
  const {
    session,
    signIn,
    signOut,
    signUp,
    user,
    updateProfile,
    changePassword,
    forgotPassword,
    resetPassword
  } = useBetterAuth();

  const [personalization, setPersonalization] = useState({
    theme: 'dark',
    language: 'en',
    robotPreferences: {
      vslamSensitivity: 'medium',
      manipulationPrecision: 'high',
      notificationLevel: 'all'
    },
    dashboardLayout: 'default'
  });

  // Load personalization from localStorage or API
  useEffect(() => {
    if (session) {
      // Load user preferences from backend
      loadUserPreferences();
    }
  }, [session]);

  const loadUserPreferences = async () => {
    try {
      // In a real implementation, this would fetch from an API
      const savedPreferences = localStorage.getItem(`user-${session?.user?.id}-preferences`);
      if (savedPreferences) {
        setPersonalization(JSON.parse(savedPreferences));
      }
    } catch (error) {
      console.error('Error loading user preferences:', error);
    }
  };

  const saveUserPreferences = async (newPreferences) => {
    try {
      // Update state
      setPersonalization(newPreferences);

      // Save to localStorage
      if (session) {
        localStorage.setItem(`user-${session?.user?.id}-preferences`, JSON.stringify(newPreferences));
      }

      // In a real implementation, this would save to backend
      console.log('Preferences saved:', newPreferences);
    } catch (error) {
      console.error('Error saving user preferences:', error);
    }
  };

  const updateRobotPreference = (key, value) => {
    const updatedPreferences = {
      ...personalization,
      robotPreferences: {
        ...personalization.robotPreferences,
        [key]: value
      }
    };
    saveUserPreferences(updatedPreferences);
  };

  const updateTheme = (theme) => {
    const updatedPreferences = {
      ...personalization,
      theme
    };
    saveUserPreferences(updatedPreferences);
  };

  const updateLanguage = (language) => {
    const updatedPreferences = {
      ...personalization,
      language
    };
    saveUserPreferences(updatedPreferences);
  };

  const value = {
    session,
    user,
    signIn,
    signOut,
    signUp,
    personalization,
    updatePersonalization: saveUserPreferences,
    updateRobotPreference,
    updateTheme,
    updateLanguage,
    loading: !session
  };

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
};

// Custom hook to use auth context
export const useAuth = () => {
  const context = useContext(AuthContext);
  if (!context) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};