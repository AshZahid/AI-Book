/**
 * Homepage Features Component for Claude Code Robot Brain
 *
 * This component displays key features and capabilities of the Claude Code Robot Brain
 * system with interactive elements and visual representations.
 *
 * Academic Focus: This implementation follows Q-Level standards with emphasis on
 * visual communication, feature highlighting, and user engagement.
 */

import React from 'react';
import clsx from 'clsx';
import Link from '@docusaurus/Link';
import styles from './styles.module.css';

const FeatureList = [
  {
    title: 'Advanced VSLAM',
    description: (
      <>
        Real-time Visual Simultaneous Localization and Mapping with <strong>VSLAM</strong> technology
        for accurate spatial awareness and navigation in dynamic environments.
      </>
    ),
    icon: '🔍',
    link: '/docs/core-concepts/vslam'
  },
  {
    title: 'Precise Manipulation',
    description: (
      <>
        Sophisticated manipulation system with force control and safety monitoring
        for complex physical tasks and object interaction.
      </>
    ),
    icon: '🦾',
    link: '/docs/core-concepts/manipulation'
  },
  {
    title: 'Intelligent Agents',
    description: (
      <>
        Modular agent framework with dynamic skill loading and lifecycle management
        for adaptable robotic behavior and task execution.
      </>
    ),
    icon: '🤖',
    link: '/docs/core-concepts/agent-framework'
  },
  {
    title: 'Edge Deployment',
    description: (
      <>
        Optimized for <strong>NVIDIA Jetson Orin Nano</strong> with efficient resource allocation
        and real-time processing capabilities.
      </>
    ),
    icon: '⚡',
    link: '/docs/edge-deployment/jetson-setup'
  },
  {
    title: 'RAG Integration',
    description: (
      <>
        Retrieval-Augmented Generation system with Claude, Context7, and GitHub
        integration for contextual knowledge and decision making.
      </>
    ),
    icon: '🧠',
    link: '/docs/rag-integration/overview'
  },
  {
    title: 'User Personalization',
    description: (
      <>
        Customizable interface with authentication, preferences, and personalized
        settings for enhanced user experience.
      </>
    ),
    icon: '👤',
    link: '/auth'
  }
];

function Feature({icon, title, description, link}) {
  return (
    <div className={clsx('col col--4')}>
      <div className="text--center">
        <div className={styles.featureIcon}>
          {icon}
        </div>
      </div>
      <div className="text--center padding-horiz--md">
        <h3>{title}</h3>
        <p>{description}</p>
        <Link className="button button--secondary" to={link}>
          Learn More
        </Link>
      </div>
    </div>
  );
}

export default function HomepageFeatures() {
  return (
    <section className={styles.features}>
      <div className="container">
        <div className="row">
          <div className="col col--12">
            <h2 className={styles.sectionTitle}>Core Capabilities</h2>
            <p className={styles.sectionDescription}>
              The Claude Code Robot Brain platform provides advanced robotics capabilities
              with real-time processing, safety systems, and intelligent decision making.
            </p>
          </div>
        </div>
        <div className="row">
          {FeatureList.map((props, idx) => (
            <Feature key={idx} {...props} />
          ))}
        </div>

        {/* Interactive Demo Section */}
        <div className={styles.interactiveDemo}>
          <div className="row">
            <div className="col col--12">
              <h2>Interactive System Demo</h2>
              <p>
                Experience the Claude Code Robot Brain capabilities through our interactive demo.
                Configure parameters and see how the system responds to different scenarios.
              </p>

              <div className={styles.demoContainer}>
                <div className={styles.demoControls}>
                  <h3>System Configuration</h3>
                  <div className={styles.controlGroup}>
                    <label>VSLAM Sensitivity</label>
                    <select>
                      <option>Low</option>
                      <option>Medium</option>
                      <option>High</option>
                    </select>
                  </div>

                  <div className={styles.controlGroup}>
                    <label>Manipulation Precision</label>
                    <select>
                      <option>Standard</option>
                      <option>High</option>
                      <option>Extreme</option>
                    </select>
                  </div>

                  <div className={styles.controlGroup}>
                    <label>Notification Level</label>
                    <select>
                      <option>Errors Only</option>
                      <option>Important</option>
                      <option>All Notifications</option>
                    </select>
                  </div>

                  <button className="button button--primary">Apply Configuration</button>
                </div>

                <div className={styles.demoVisualization}>
                  <h3>System Status</h3>
                  <div className={styles.statusGrid}>
                    <div className={styles.statusItem}>
                      <span className={styles.statusIcon}>🟢</span>
                      <span>VSLAM Active</span>
                    </div>
                    <div className={styles.statusItem}>
                      <span className={styles.statusIcon}>🟢</span>
                      <span>Communication Online</span>
                    </div>
                    <div className={styles.statusItem}>
                      <span className={styles.statusIcon}>🟢</span>
                      <span>Actuators Ready</span>
                    </div>
                    <div className={styles.statusItem}>
                      <span className={styles.statusIcon}>🟡</span>
                      <span>Battery: 85%</span>
                    </div>
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      </div>
    </section>
  );
}