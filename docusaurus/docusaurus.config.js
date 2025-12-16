/**
 * Docusaurus Configuration for Claude Code Robot Brain
 *
 * This configuration file sets up the Docusaurus documentation site
 * for the Claude Code Robot Brain system with navigation and interactive elements.
 *
 * Academic Focus: This implementation follows Q-Level standards with emphasis on
 * documentation quality, user experience, and integration with robotics systems.
 */

import { themes as prismThemes } from 'prism-react-renderer';

/** @type {import('@docusaurus/types').Config} */
const config = {
  title: 'Claude Code Robot Brain',
  tagline: 'Advanced Robotics Platform with VSLAM and Manipulation',
  favicon: 'img/favicon.ico',

  // Set the production url of your site here
  url: 'https://claude-code-robot-brain.com',
  // Set the /<baseUrl>/ pathname under which your site is served
  // For GitHub pages deployment, it is often '/<projectName>/'
  baseUrl: '/',

  // GitHub pages deployment config.
  organizationName: 'claude-code',
  projectName: 'robot-brain',

  onBrokenLinks: 'throw',
  onBrokenMarkdownLinks: 'warn',

  i18n: {
    defaultLocale: 'en',
    locales: ['en', 'ur'],
  },

  presets: [
    [
      'classic',
      /** @type {import('@docusaurus/preset-classic').Options} */
      ({
        docs: {
          sidebarPath: './sidebars.js',
          editUrl: 'https://github.com/claude-code/robot-brain/edit/main/docusaurus/',
        },
        blog: {
          showReadingTime: true,
          editUrl: 'https://github.com/claude-code/robot-brain/edit/main/docusaurus/',
        },
        theme: {
          customCss: './src/css/custom.css',
        },
      }),
    ],
  ],

  themeConfig:
    /** @type {import('@docusaurus/preset-classic').ThemeConfig} */
    ({
      // Replace with your project's social card
      image: 'img/docusaurus-social-card.jpg',
      navbar: {
        title: 'Claude Code Robot Brain',
        logo: {
          alt: 'Claude Code Robot Brain Logo',
          src: 'img/logo.svg',
        },
        items: [
          {
            type: 'docSidebar',
            sidebarId: 'tutorialSidebar',
            position: 'left',
            label: 'Docs',
          },
          { to: '/blog', label: 'Blog', position: 'left' },
          {
            type: 'localeDropdown',
            position: 'right',
          },
          {
            href: 'https://github.com/claude-code/robot-brain',
            label: 'GitHub',
            position: 'right',
          },
          {
            to: '/auth',
            label: 'Sign In',
            position: 'right',
          },
        ],
      },
      footer: {
        style: 'dark',
        links: [
          {
            title: 'Docs',
            items: [
              {
                label: 'Tutorial',
                to: '/docs/intro',
              },
            ],
          },
          {
            title: 'Community',
            items: [
              {
                label: 'Stack Overflow',
                href: 'https://stackoverflow.com/questions/tagged/claude-code-robot-brain',
              },
              {
                label: 'Discord',
                href: 'https://discordapp.com/invite/claude-code',
              },
              {
                label: 'Twitter',
                href: 'https://twitter.com/claudecode',
              },
            ],
          },
          {
            title: 'More',
            items: [
              {
                label: 'Blog',
                to: '/blog',
              },
              {
                label: 'GitHub',
                href: 'https://github.com/claude-code/robot-brain',
              },
            ],
          },
        ],
        copyright: `Copyright © ${new Date().getFullYear()} Claude Code Robot Brain Project. Built with Docusaurus.`,
      },
      prism: {
        theme: prismThemes.github,
        darkTheme: prismThemes.dracula,
      },
    }),
};

export default config;