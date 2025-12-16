/**
 * Sidebar Configuration for Claude Code Robot Brain Documentation
 *
 * This file defines the sidebar navigation structure for the Docusaurus site
 * with organized documentation sections for the Claude Code Robot Brain system.
 *
 * Academic Focus: This implementation follows Q-Level standards with emphasis on
 * logical information organization, user navigation, and comprehensive documentation.
 */

/** @type {import('@docusaurus/plugin-content-docs').SidebarsConfig} */
const sidebars = {
  tutorialSidebar: [
    'intro',
    {
      type: 'category',
      label: 'Project Overview',
      items: [
        'Module5_Implementation_Summary',
        'Module6_Implementation_Summary',
        'chapter_10_5_agent_skills'
      ],
    },
    {
      type: 'category',
      label: 'System Specifications',
      items: [
        'agent_framework_specifications',
        'realsense_vslam_specifications',
        'edge_deployment_architecture'
      ],
    },
    {
      type: 'category',
      label: 'Technical Setup',
      items: [
        'isaac_sim_setup',
        'ros2_concepts'
      ],
    },
    {
      type: 'category',
      label: 'Core Components',
      items: [
        'agent_framework_specifications',
        'agent_framework_urdu_terminology'
      ],
    },
    {
      type: 'category',
      label: 'VSLAM System',
      items: [
        'realsense_vslam_specifications',
        'vslam_urdu_terminology'
      ],
    },
    {
      type: 'category',
      label: 'Simulation & Validation',
      items: [
        'simulation_accuracy_validation',
        'isaac_sim_urdu_terminology'
      ],
    },
    {
      type: 'category',
      label: 'Multilingual Support',
      items: [
        'urdu_terminology',
        'urdu_translation_readiness',
        'agent_framework_urdu_terminology',
        'vslam_urdu_terminology',
        'isaac_sim_urdu_terminology'
      ],
    },
    {
      type: 'category',
      label: 'Academic Documentation',
      items: [
        'final_textbook_chapter'
      ],
    },
    'glossary'
  ],
};

export default sidebars;