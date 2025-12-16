import React, { useState } from 'react';
import clsx from 'clsx';
import styles from './PersonalizationBar.module.css';

type PersonalizationBarProps = {
  className?: string;
};

const PersonalizationBar: React.FC<PersonalizationBarProps> = ({ className }) => {
  const [isLoggedIn, setIsLoggedIn] = useState(false);
  const [showAuthModal, setShowAuthModal] = useState(false);
  const [showLogin, setShowLogin] = useState(true);

  const handleTranslate = () => {
    // In a real implementation, this would handle translation to Urdu
    alert('Translation to Urdu functionality would be implemented here');
  };

  const handlePersonalize = () => {
    if (!isLoggedIn) {
      setShowAuthModal(true);
    } else {
      // Personalization options for logged-in users
      alert('Personalization options would appear here');
    }
  };

  const handleAuthSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    // In a real implementation, this would handle authentication
    setIsLoggedIn(true);
    setShowAuthModal(false);
  };

  return (
    <div className={clsx(styles.personalizationBar, className)}>
      <div className={styles.buttonsContainer}>
        <button
          className={clsx('button button--secondary', styles.translateButton)}
          onClick={handleTranslate}
        >
          🇵🇰 Translate to Urdu
        </button>
        <button
          className={clsx('button button--primary', styles.personalizeButton)}
          onClick={handlePersonalize}
        >
          {isLoggedIn ? '👤 Personalized' : '👤 Personalize Content'}
        </button>
      </div>

      {/* Authentication Modal */}
      {showAuthModal && (
        <div className={styles.modalOverlay} onClick={() => setShowAuthModal(false)}>
          <div className={styles.modalContent} onClick={(e) => e.stopPropagation()}>
            <div className={styles.modalHeader}>
              <h3>{showLogin ? 'Sign In' : 'Sign Up'}</h3>
              <button className={styles.closeButton} onClick={() => setShowAuthModal(false)}>
                ×
              </button>
            </div>

            <form onSubmit={handleAuthSubmit} className={styles.authForm}>
              <div className={styles.formGroup}>
                <label htmlFor="email">Email</label>
                <input
                  type="email"
                  id="email"
                  placeholder="your@email.com"
                  required
                  className={styles.formInput}
                />
              </div>

              <div className={styles.formGroup}>
                <label htmlFor="password">Password</label>
                <input
                  type="password"
                  id="password"
                  placeholder="••••••••"
                  required
                  className={styles.formInput}
                />
              </div>

              {!showLogin && (
                <div className={styles.formGroup}>
                  <label htmlFor="name">Full Name</label>
                  <input
                    type="text"
                    id="name"
                    placeholder="Your Name"
                    required
                    className={styles.formInput}
                  />
                </div>
              )}

              <button type="submit" className={clsx('button button--primary', styles.submitButton)}>
                {showLogin ? 'Sign In' : 'Sign Up'}
              </button>
            </form>

            <div className={styles.authToggle}>
              <p>
                {showLogin
                  ? "Don't have an account? "
                  : "Already have an account? "}
                <button
                  className={styles.toggleButton}
                  onClick={() => setShowLogin(!showLogin)}
                >
                  {showLogin ? 'Sign Up' : 'Sign In'}
                </button>
              </p>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default PersonalizationBar;