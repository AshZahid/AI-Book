import React, { ReactNode } from 'react';
import clsx from 'clsx';
import styles from './ThreeColumnLayout.module.css';

type ThreeColumnLayoutProps = {
  children: ReactNode;
  leftColumn?: ReactNode;
  rightColumn?: ReactNode;
  className?: string;
};

const ThreeColumnLayout: React.FC<ThreeColumnLayoutProps> = ({
  children,
  leftColumn,
  rightColumn,
  className
}) => {
  return (
    <div className={clsx(styles.threeColumnLayout, className)}>
      <div className={styles.container}>
        {leftColumn && (
          <aside className={styles.leftColumn}>
            {leftColumn}
          </aside>
        )}

        <main className={styles.mainColumn}>
          {children}
        </main>

        {rightColumn && (
          <aside className={styles.rightColumn}>
            {rightColumn}
          </aside>
        )}
      </div>
    </div>
  );
};

export default ThreeColumnLayout;