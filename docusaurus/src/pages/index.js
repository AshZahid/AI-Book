/**
 * Home Page for Claude Code Robot Brain Documentation
 *
 * This page provides an interactive landing page for the Claude Code Robot Brain
 * documentation site with navigation elements and system overview.
 *
 * Academic Focus: This implementation follows Q-Level standards with emphasis on
 * user experience, information architecture, and interactive system demonstration.
 */

import React from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import useDocusaurusContext from '@docusaurus/useDocusaurusContext';
import Layout from '@theme/Layout';
import HomepageFeatures from '@site/src/components/HomepageFeatures';

import styles from './index.module.css';

function HomepageHeader() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <header className={clsx('hero hero--primary', styles.heroBanner)}>
      <div className="container">
        <h1 className="hero__title">{siteConfig.title}</h1>
        <p className="hero__subtitle">{siteConfig.tagline}</p>
        <div className={styles.buttons}>
          <Link
            className="button button--secondary button--lg"
            to="/docs/intro">
            Get Started - 5 min ⏱️
          </Link>
          <Link
            className="button button--primary button--lg"
            to="/auth">
            Sign In
          </Link>
        </div>
      </div>
    </header>
  );
}

export default function Home() {
  const {siteConfig} = useDocusaurusContext();
  return (
    <Layout
      title={`Hello from ${siteConfig.title}`}
      description="Advanced Robotics Platform with VSLAM and Manipulation">
      <HomepageHeader />
      <main>
        <HomepageFeatures />
      </main>
    </Layout>
  );
}