import type {SidebarsConfig} from '@docusaurus/plugin-content-docs';

// This runs in Node.js - Don't use client-side code here (browser APIs, JSX...)

/**
 * Creating a sidebar enables you to:
 - create an ordered group of docs
 - render a sidebar for each doc of that group
 - provide next/previous navigation

 The sidebars can be generated from the filesystem, or explicitly defined here.

 Create as many sidebars as you want.
 */
const sidebars: SidebarsConfig = {
  // Manual sidebar structure for the AI-Robot Brain Development chapter
  tutorialSidebar: [
    {
      type: 'category',
      label: 'AI Robotics: Introduction to Artificial Intelligence in Robotic Systems',
      collapsed: false,
      items: [
        'intro',
        {
          type: 'category',
          label: 'Module 1: AI Fundamentals and Introduction to Robotics',
          items: [
            'module-10-1-ros2-setup',
          ],
        },
        {
          type: 'category',
          label: 'Module 2: AI Perception Systems',
          items: [
            'module-10-2-isaac-sim-config',
          ],
        },
        {
          type: 'category',
          label: 'Module 3: AI Decision Making and Planning',
          items: [
            'module-10-3-realsense-vslam',
          ],
        },
        {
          type: 'category',
          label: 'Module 4: AI Control Systems and Actuator Management',
          items: [
            'module-10-4-agent-framework',
          ],
        },
        {
          type: 'category',
          label: 'Module 5: Physical Capabilities and Manipulation with AI',
          items: [
            'module-10-5-agent-skills',
          ],
        },
        {
          type: 'category',
          label: 'Module 6: ROS Integration and Real-World Deployment',
          items: [
            'module-10-6-edge-deployment',
          ],
        },
        {
          type: 'category',
          label: 'RAG System Integration',
          items: [
            'rag-system',
          ],
        },
      ],
    },
  ],
};

export default sidebars;
