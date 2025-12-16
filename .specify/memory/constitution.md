<!-- Sync Impact Report:
Version change: 0.0.0 → 1.0.0
Modified principles: None (initial creation)
Added sections: Project Goals & Scoring Mandates, Book Structure and Agentic Integration, Style, Formatting, and User Interface (UI/UX) Mandate
Removed sections: None
Templates requiring updates:
  ✅ .specify/templates/plan-template.md
  ✅ .specify/templates/spec-template.md
  ✅ .specify/templates/tasks-template.md
  ✅ .specify/templates/commands/*.md
  ✅ README.md, docs/quickstart.md, or agent-specific guidance files
Follow-up TODOs: None
-->
# Physical AI & Humanoid Robotics: A Q-Level Textbook Constitution

## Core Principles

### I. Q-Level Quality & Engineering Focus
To produce an integrated, project-based textbook that achieves Q-Level quality, focused on engineering and robotics, preparing students for the Panaversity Certified Agentic & Robotic AI Engineer program. The target audience is Intermediate to Advanced Engineering, Robotics, and Computer Science students with basic Python knowledge, seeking expertise in Agentic Physical AI.

### II. Mandated Feature Integration
All content must mandate the placement and structure for:
- **FRONTEND/AUTH**: A post-chapter section in Part 3 detailing **Sign-up/Sign-in** implementation using **betterauth.com** for personalization features.
- **URDU TRANSLATION**: Every chapter must use clear, isolated technical terms and headings to facilitate accurate translation into Urdu.

### III. Structured Book Architecture
The book must be divided into three Parts:
- **Part I: Robotics Fundamentals & Kinematics (ROS 2 & Digital Twin)**
  1. Introduction to Physical AI and Robotics
  2. ROS 2 Fundamentals for Robotics Engineers
  3. Kinematics for Robotic Manipulators: Theory and Practice
  4. Building Digital Twins with URDF and Gazebo
  5. Sensors and Perception: Integrating **Intel RealSense D435i** with ROS 2
  6. Robot Navigation and Localization with VSLAM
- **Part II: Agentic AI for Physical Control (NVIDIA Isaac Sim & Agent Skills)**
  7. Introduction to Agentic AI in Robotics
  8. **NVIDIA Isaac Sim** for High-Fidelity Robot Simulation
  9. Developing Agent Skills for Complex Tasks
  10. Reinforcement Learning for Physical AI Control
  11. Multi-Agent Systems and Collaboration in Robotics
  12. Real-world Deployment Strategies for Simulated Agents
- **Part III: Deployment, Ethics, and Conversational Robotics**
  13. Edge AI Deployment with **NVIDIA Jetson Orin Nano**
  14. Ethical Considerations in Humanoid Robotics
  15. Conversational AI for Human-Robot Interaction
  16. Advanced Humanoid Robot Programming Concepts
  17. System Integration and End-to-End Project Development
  18. Future Trends in Physical AI and Humanoid Robotics

### IV. RAG System Mandate
A dedicated architecture section must describe the integration and use of the **RAG Chatbot** (using **Claude**, **Context7**, and **GitHub** data) for contextual content retrieval.

### V. Academic Tone & Technical Formatting
The tone and voice must be strictly Academic, Highly Technical, and Deployment-Focused, suitable for a university engineering course. Use a clear, objective third-person voice. All key technical terms, hardware names (e.g., **NVIDIA Jetson Orin Nano**, **Intel RealSense D435i**), and software names must be **bolded** on first mention. All code examples must use the **python** or **yaml** language identifier.

### VI. Docusaurus UI/UX Optimization
The User Interface standards are:
- **A. Navigation**: Mandate a Three-Column Layout (Left: Table of Contents, Center: Content, Right: RAG Chatbot/Interactive Element).
- **B. Color Scheme**: Define a professional, technical color palette (e.g., Dark blue, charcoal grey, and neon accent for code/links).
- **C. Interactive Elements**: Define the placement and design of two crucial persistent UI components:
  - The "**Personalize Content**" Button: Must be a persistent button at the start of every chapter.
  - The "**Translate to Urdu**" Button: Must be a persistent button placed adjacent to the "**Personalize**" button.

## Governance
This Constitution supersedes all other content generation guidelines and practices. Amendments require documentation, approval, and a migration plan. All PRs and content reviews must verify compliance with these principles. Complexity in content or features must always be justified.

**Version**: 1.0.0 | **Ratified**: 2025-12-06 | **Last Amended**: 2025-12-06