"""
Glossary of Technical Terms with Urdu Equivalents
=================================================

This module provides a comprehensive glossary of technical terms used in the AI-Robot Brain Development project
with their Urdu translations. This is designed to support multilingual documentation and educational content.

Author: Claude Code
Date: 2025-12-12
"""

# Technical Glossary with Urdu Translations
TECHNICAL_GLOSSARY = {
    # Robotics and AI Terms
    "Robotics": {
        "urdu": "روبوٹکس",
        "definition": "The branch of technology that deals with the design, construction, operation, and application of robots."
    },
    "Artificial Intelligence": {
        "urdu": "مصنوعی ذہانت",
        "definition": "The simulation of human intelligence processes by machines, especially computer systems."
    },
    "Machine Learning": {
        "urdu": "مشین لرننگ",
        "definition": "An application of AI that provides systems the ability to automatically learn and improve from experience."
    },
    "Deep Learning": {
        "urdu": "گہری سیکھنا",
        "definition": "A subset of machine learning based on artificial neural networks with representation learning."
    },
    "Computer Vision": {
        "urdu": "کمپیوٹر وژن",
        "definition": "An interdisciplinary scientific field that deals with how computers can gain high-level understanding from digital images."
    },
    "Natural Language Processing": {
        "urdu": "قدرتی زبان کی پروسیسنگ",
        "definition": "A subfield of linguistics, computer science, and artificial intelligence concerned with the interactions between computers and human language."
    },

    # VSLAM Specific Terms
    "Visual SLAM": {
        "urdu": "بصری ہم آہنگ مقام کاری اور نقشہ سازی",
        "definition": "Simultaneous Localization and Mapping using visual sensors like cameras."
    },
    "Simultaneous Localization and Mapping": {
        "urdu": "ہم آہنگ مقام کاری اور نقشہ سازی",
        "definition": "The computational problem of constructing or updating a map of an unknown environment while simultaneously keeping track of an agent's location within it."
    },
    "Feature Detection": {
        "urdu": "خصوصیات کا انخلا",
        "definition": "The process of computing abstractions of image information and making local decisions at every image point whether there is an image feature or not."
    },
    "Feature Matching": {
        "urdu": "خصوصیات کا مطابقت",
        "definition": "The process of associating similar features in different images of the same scene."
    },
    "Pose Estimation": {
        "urdu": "پوز کا تخمینہ",
        "definition": "The problem of determining the position and orientation of an object relative to a camera."
    },
    "Point Cloud": {
        "urdu": "نقطہ بادل",
        "definition": "A set of data points in space, representing the external surface of an object."
    },
    "Depth Estimation": {
        "urdu": "گہرائی کا تخمینہ",
        "definition": "The process of predicting depth information from one or more images."
    },

    # Manipulation Terms
    "Robotic Manipulation": {
        "urdu": "روبوٹک مینیپولیشن",
        "definition": "The process of using a robotic manipulator to interact with objects in the environment."
    },
    "Grasping": {
        "urdu": "پکڑنا",
        "definition": "The process of securely holding an object using a robotic end-effector."
    },
    "Pick and Place": {
        "urdu": "اٹھاؤ اور رکھو",
        "definition": "A robotic operation involving picking up an object from one location and placing it at another."
    },
    "End Effector": {
        "urdu": "اینڈ ایفیکٹر",
        "definition": "The device at the end of a robotic arm designed to interact with the environment."
    },
    "Inverse Kinematics": {
        "urdu": "انورس کنیمیٹکس",
        "definition": "The use of kinematic equations to determine the joint parameters that provide a desired position of the end-effector."
    },
    "Forward Kinematics": {
        "urdu": "فارورڈ کنیمیٹکس",
        "definition": "The use of the kinematic equations to determine the position of the end-effector from specified values of joint parameters."
    },
    "Force Control": {
        "urdu": "فورس کنٹرول",
        "definition": "A control method that regulates the forces applied by a robot to its environment."
    },
    "Compliance Control": {
        "urdu": "کمپلاینس کنٹرول",
        "definition": "A control method that allows a robot to adapt its motion based on sensed forces."
    },

    # Sensor Terms
    "RGB-D Sensor": {
        "urdu": "آر جی بی ڈی سینسر",
        "definition": "A sensor that captures color (RGB) and depth (D) information simultaneously."
    },
    "RealSense": {
        "urdu": "ریل سینس",
        "definition": "Intel's stereo camera technology that enables devices to perceive the world like humans do."
    },
    "IMU": {
        "urdu": "آئی ایم یو",
        "definition": "Inertial Measurement Unit - an electronic device that measures and reports a body's specific force, angular rate, and sometimes the magnetic field surrounding the body."
    },
    "LiDAR": {
        "urdu": "لائیڈر",
        "definition": "Light Detection and Ranging - a remote sensing method that uses light in the form of a pulsed laser to measure distances."
    },
    "Stereo Vision": {
        "urdu": "سٹیریو وژن",
        "definition": "A method of using two cameras to obtain depth information from images."
    },

    # ROS 2 Terms
    "ROS 2": {
        "urdu": "آر او ایس 2",
        "definition": "Robot Operating System 2 - a flexible framework for writing robot software."
    },
    "Node": {
        "urdu": "نود",
        "definition": "A process that performs computation in ROS 2."
    },
    "Topic": {
        "urdu": "ٹاپک",
        "definition": "A named bus over which nodes exchange messages in ROS 2."
    },
    "Service": {
        "urdu": "سروس",
        "definition": "A synchronous request/response communication pattern in ROS 2."
    },
    "Action": {
        "urdu": "ایکشن",
        "definition": "A goal-oriented communication pattern in ROS 2 that can be preempted."
    },
    "Message": {
        "urdu": "میسج",
        "definition": "A data structure exchanged between nodes in ROS 2."
    },

    # Isaac Sim Terms
    "Isaac Sim": {
        "urdu": "آئزک سیم",
        "definition": "NVIDIA's robotics simulation application based on NVIDIA Omniverse."
    },
    "Omniverse": {
        "urdu": "اومنی ورس",
        "definition": "NVIDIA's simulation and collaboration platform for 3D design workflows."
    },
    "USD": {
        "urdu": "USD",
        "definition": "Universal Scene Description - Pixar's scene description and authoring file format."
    },
    "PhysX": {
        "urdu": "فزکس",
        "definition": "NVIDIA's physics engine for real-time simulation of rigid bodies."
    },

    # Software Engineering Terms
    "Agent Framework": {
        "urdu": "ایجنٹ فریم ورک",
        "definition": "A software framework that provides the infrastructure for developing and executing agent-based systems."
    },
    "Skill Registry": {
        "urdu": "مہارت رجسٹری",
        "definition": "A system component that maintains and manages available skills for agents."
    },
    "Configuration Management": {
        "urdu": "کنفیگریشن مینجمنٹ",
        "definition": "The process of systematically handling changes to a system's configuration in a controlled and orderly manner."
    },
    "Error Handling": {
        "urdu": "خرابی کا سامنا",
        "definition": "The process of responding to and recovering from error conditions in software."
    },
    "Fallback Behavior": {
        "urdu": "واپسی کا طرز عمل",
        "definition": "A secondary operational mode used when the primary system fails."
    },
    "Health Monitoring": {
        "urdu": "صحت کی نگرانی",
        "definition": "The continuous assessment of system performance and operational status."
    },
    "Recovery Procedure": {
        "urdu": "بازیافت کا طریقہ کار",
        "definition": "A systematic approach to restore normal operation after a failure."
    },

    # Performance Terms
    "Latency": {
        "urdu": "دیری",
        "definition": "The time delay between the cause and the effect of some change in a system."
    },
    "Throughput": {
        "urdu": "پار گاہ",
        "definition": "The maximum rate at which something can be processed."
    },
    "Real-time Processing": {
        "urdu": "ریل ٹائم پروسیسنگ",
        "definition": "Processing that must occur within strict time constraints."
    },
    "Performance Monitoring": {
        "urdu": "کارکردگی کی نگرانی",
        "definition": "The systematic observation and analysis of system performance metrics."
    },

    # Academic Terms
    "Academic Rigor": {
        "urdu": "اکیڈمک سختی",
        "definition": "The quality of being intellectually thorough, careful, and exacting in academic work."
    },
    "Q-Level Quality": {
        "urdu": "کیو لیول کوالٹی",
        "definition": "A high standard of quality and rigor suitable for academic and research purposes."
    },
    "Educational Annotation": {
        "urdu": "تعلیمی تشریح",
        "definition": "Explanatory notes or comments added to code or documentation for educational purposes."
    },
    "Simulation-to-Real Transfer": {
        "urdu": "سیمیولیشن سے ریل ٹرانسفر",
        "definition": "The process of applying knowledge or skills learned in simulation to real-world scenarios."
    }
}

# Additional Technical Terms for Robotics
ROBOTICS_TECHNICAL_TERMS = {
    "Degrees of Freedom": {
        "urdu": "آزادی کی ڈگریاں",
        "definition": "The number of parameters that define the configuration of a mechanical system."
    },
    "Workspace": {
        "urdu": "ورک سپیس",
        "definition": "The space within which the robot manipulator can operate."
    },
    "Trajectory Planning": {
        "urdu": "ٹریجکٹری منصوبہ بندی",
        "definition": "The process of creating a path that a robot will follow to complete a task."
    },
    "Path Planning": {
        "urdu": "راستہ منصوبہ بندی",
        "definition": "The process of determining a route from a starting point to a destination."
    },
    "Motion Planning": {
        "urdu": "موشن منصوبہ بندی",
        "definition": "The task of finding a sequence of valid configurations that moves an object from a source to a destination."
    },
    "Kinematics": {
        "urdu": "کنیمیٹکس",
        "definition": "The study of motion without considering the forces that cause it."
    },
    "Dynamics": {
        "urdu": "ڈائینامکس",
        "definition": "The study of forces and their effects on motion."
    },
    "Control Theory": {
        "urdu": "کنٹرول تھیوری",
        "definition": "An interdisciplinary branch of engineering and mathematics that deals with the behavior of dynamical systems."
    },
    "Feedback Control": {
        "urdu": "فیڈ بیک کنٹرول",
        "definition": "A control system that uses feedback to regulate its output."
    },
    "PID Controller": {
        "urdu": "PID کنٹرولر",
        "definition": "A control loop feedback mechanism widely used in industrial control systems."
    }
}

# Combined glossary
FULL_GLOSSARY = {**TECHNICAL_GLOSSARY, **ROBOTICS_TECHNICAL_TERMS}

def get_urdu_translation(term: str) -> str:
    """
    Get the Urdu translation for a given technical term.

    Args:
        term: English technical term

    Returns:
        Urdu translation of the term
    """
    term_lower = term.lower()
    for eng_term, data in FULL_GLOSSARY.items():
        if eng_term.lower() == term_lower:
            return data["urdu"]
    return term  # Return original if not found

def get_term_definition(term: str) -> str:
    """
    Get the definition for a given technical term.

    Args:
        term: English technical term

    Returns:
        Definition of the term
    """
    term_lower = term.lower()
    for eng_term, data in FULL_GLOSSARY.items():
        if eng_term.lower() == term_lower:
            return data["definition"]
    return f"Definition not found for term: {term}"

def get_all_urdu_terms() -> dict:
    """
    Get all terms with their Urdu translations.

    Returns:
        Dictionary mapping English terms to Urdu translations
    """
    return {eng: data["urdu"] for eng, data in FULL_GLOSSARY.items()}

def print_glossary():
    """
    Print the complete glossary in a formatted way.
    """
    print("=== Technical Glossary with Urdu Equivalents ===\n")
    for i, (term, data) in enumerate(FULL_GLOSSARY.items(), 1):
        print(f"{i:3d}. {term:<30} | {data['urdu']:<30} | {data['definition']}")
        print()


if __name__ == "__main__":
    # Example usage
    print_glossary()

    # Test specific lookups
    print("=== Specific Lookups ===")
    test_terms = ["Visual SLAM", "Robotics", "Feature Detection", "Grasping"]
    for term in test_terms:
        urdu = get_urdu_translation(term)
        definition = get_term_definition(term)
        print(f"{term} -> {urdu}")
        print(f"  Definition: {definition}\n")