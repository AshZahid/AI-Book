---
id: 1
title: Created Constitution for Physical AI & Humanoid Robotics Textbook
stage: constitution
date: 2025-12-06
surface: agent
model: claude-sonnet-4-5-20250929
feature: none
branch: master
user: unknown
command: /sp.constitution
labels: [constitution, project-setup]
links:
  spec: null
  ticket: null
  adr: null
  pr: null
files:
  - .specify/memory/constitution.md
tests:
null
---

## Prompt

You are an expert Chief Editor and Project Manager, tasked with creating the foundational *Constitution File* in *Markdown format* for the Hackathon book: *"Physical AI & Humanoid Robotics: A Q-Level Textbook."* This file is the single source of truth for all content generation by Claude.

*I. PROJECT GOALS & SCORING MANDATES*

1.  *Primary Goal (Q-Level):* To produce an integrated, project-based textbook that achieves Q-Level quality, focus on engineering and robotics, preparing students for the Panaversity Certified Agentic & Robotic AI Engineer program.
2.  *Target Audience:* Intermediate to Advanced Engineering, Robotics, and Computer Science students with basic Python knowledge, seeking expertise in Agentic Physical AI.
3.  *Mandatory Compliance* The Constitution must mandate the placement and structure for the following:
    * *FRONTEND/AUTH:* A post-chapter section in Part 3 detailing *Sign-up/Sign-in* implementation using *betterauth.com* for personalization features.
    * *URDU TRANSLATION:* Mandate the use of clear, isolated technical terms and headings in every chapter to *facilitate accurate translation into Urdu*

*II. BOOK STRUCTURE AND AGENTIC INTEGRATION*

1.  *Required Parts:* The book must be divided into three Parts based on the Course Details:
    * *Part I: Robotics Fundamentals & Kinematics (ROS 2 & Digital Twin)*
    * *Part II: Agentic AI for Physical Control (NVIDIA Isaac Sim & Agent Skills)*
    * *Part III: Deployment, Ethics, and Conversational Robotics*
2.  *Chapter Outline:* Provide 6 detailed chapter titles for *each* of the three parts (18 total), ensuring titles integrate the required technologies (ROS 2, Isaac Sim, Agent Skills, VSLAM, and Kinematics).
3.  *RAG System Mandate:* Mandate a dedicated architecture section describing the integration and use of the *RAG Chatbot* (using Claude, Context7, and GitHub data) for contextual content retrieval.

*III. STYLE, FORMATTING, AND USER INTERFACE (UI/UX) MANDATE*

1.  *Tone & Voice:* Strictly *Academic, Highly Technical, and Deployment-Focused*, suitable for a university engineering course. Use a clear, objective third-person voice.
2.  *Formatting Rules:* All key technical terms, hardware names (e.g., *NVIDIA Jetson Orin Nano, **Intel RealSense D435i), and software names must be **bolded* on first mention. All code examples must use the **python** or **yaml** language identifier.
3.  *UI/UX DESIGN MANDATE (Docusaurus Optimization):* The Constitution MUST define the User Interface standards:
    * *A. Navigation:* Mandate a *Three-Column Layout* (Left: Table of Contents, Center: Content, Right: RAG Chatbot/Interactive Element).
    * *B. Color Scheme:* Define a *professional, technical color palette* (e.g., Dark blue, charcoal grey, and neon accent for code/links).
    * *C. Interactive Elements:* Define the placement and design of two crucial persistent UI components:
        * *The "Personalize Content" Button:* Must be a persistent button at the start of every chapter.
        * *The "Translate to Urdu" Button:* Must be a persistent button placed adjacent to the "Personalize" button.

Generate the complete Constitution File content now.

## Response snapshot

Successfully created and wrote the Constitution File for "Physical AI & Humanoid Robotics: A Q-Level Textbook" to .specify/memory/constitution.md, outlining project goals, book structure, content mandates, and UI/UX design standards.

## Outcome

- ✅ Impact: Created the foundational Constitution file for the project.
- 🧪 Tests: null
- 📁 Files: Created .specify/memory/constitution.md
- 🔁 Next prompts: Continue with project setup or content generation based on the constitution.
- 🧠 Reflection: Successfully parsed the user's detailed request and translated it into a structured markdown document.

## Evaluation notes (flywheel)

- Failure modes observed: None
- Graders run and results (PASS/FAIL): null
- Prompt variant (if applicable): null
- Next experiment (smallest change to try): null
