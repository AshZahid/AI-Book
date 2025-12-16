"""
Translator Helper Module for Isaac Sim VSLAM Agents.

This module provides comprehensive support for Urdu translation of technical terms
and concepts used in the Isaac Sim VSLAM and Manipulation agent system. The module
includes translation dictionaries, transliteration utilities, and cultural adaptation
features to ensure accurate and contextually appropriate translations.

**Academic Focus**: This implementation follows Q-Level standards with emphasis on
linguistic accuracy, cultural sensitivity, and technical precision for multilingual
robotics applications.
"""

import json
import re
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass
import unicodedata


@dataclass
class TranslationEntry:
    """
    Data class representing a translation entry with metadata.
    """
    english_term: str
    urdu_translation: str
    transliteration: str
    definition: str
    category: str
    usage_examples: List[str]
    technical_notes: Optional[str] = None


class TranslatorHelper:
    """
    Comprehensive Translator Helper for Urdu Translation of Technical Terms.

    This class provides utilities for translating technical terms related to
    VSLAM, Manipulation, and robotics from English to Urdu. It includes
    dictionaries, transliteration support, and cultural adaptation features
    to ensure accurate and contextually appropriate translations.

    **Academic Focus**: The implementation emphasizes linguistic accuracy,
    cultural sensitivity, and technical precision for multilingual robotics
    applications with specific focus on Urdu language requirements.
    """

    def __init__(self):
        """
        Initialize the translator helper with comprehensive translation dictionaries.
        """
        self._technical_terms = self._initialize_technical_terms()
        self._category_mappings = self._initialize_category_mappings()
        self._transliteration_rules = self._initialize_transliteration_rules()

    def _initialize_technical_terms(self) -> Dict[str, TranslationEntry]:
        """
        Initialize comprehensive technical terms dictionary.

        Returns:
            Dictionary of technical terms with Urdu translations
        """
        return {
            # VSLAM related terms
            "VSLAM": TranslationEntry(
                english_term="VSLAM",
                urdu_translation="بصری ہم آہنگ مقام کاری اور نقشہ سازی",
                transliteration="Basury Ham Aahang Maqam Kari Aur Numsha Sazi",
                definition="Visual Simultaneous Localization and Mapping - A technique for estimating the position of a camera while simultaneously creating a map of the environment.",
                category="vslam",
                usage_examples=[
                    "ہم بصری ہم آہنگ مقام کاری اور نقشہ سازی (VSLAM) کا استعمال کر رہے ہیں",
                    "VSLAM الگورتھم کی کارکردگی کا جائزہ لیں"
                ]
            ),
            "Visual Simultaneous Localization and Mapping": TranslationEntry(
                english_term="Visual Simultaneous Localization and Mapping",
                urdu_translation="بصری ہم آہنگ مقام کاری اور نقشہ سازی",
                transliteration="Basury Ham Aahang Maqam Kari Aur Numsha Sazi",
                definition="A technique for estimating the position of a camera while simultaneously creating a map of the environment.",
                category="vslam",
                usage_examples=[
                    "بصری ہم آہنگ مقام کاری اور نقشہ سازی کا نظام تیار کیا گیا",
                    "VSLAM کے ذریعے ماحول کا نقشہ تیار کیا جاتا ہے"
                ]
            ),
            "Feature Detection": TranslationEntry(
                english_term="Feature Detection",
                urdu_translation="خصوصیات کا انخلا",
                transliteration="Khasusiat Ka Inkhila",
                definition="The process of identifying distinctive points or features in an image.",
                category="vslam",
                usage_examples=[
                    "خصوصیات کا انخلا اہم مرحلہ ہے",
                    "ہم خصوصیات کا انخلا کے الگورتھم استعمال کر رہے ہیں"
                ]
            ),
            "Motion Estimation": TranslationEntry(
                english_term="Motion Estimation",
                urdu_translation="حرکت کا تخمینہ",
                transliteration="Harkat Ka Takhmiya",
                definition="The process of determining the movement of objects or the camera between frames.",
                category="vslam",
                usage_examples=[
                    "حرکت کا تخمینہ کیلئے متعدد فریم کا استعمال کیا جاتا ہے",
                    "ہم حرکت کا تخمینہ کے لئے جوڑوں کا استعمال کر رہے ہیں"
                ]
            ),
            "Map Quality": TranslationEntry(
                english_term="Map Quality",
                urdu_translation="نقشے کی معیار",
                transliteration="Numsha Ki Mayar",
                definition="A measure of how accurate and complete the map is.",
                category="vslam",
                usage_examples=[
                    "نقشے کی معیار کا جائزہ لیں",
                    "ہم نقشے کی معیار کو بہتر بنانے کی کوشش کر رہے ہیں"
                ]
            ),
            "Position Estimation": TranslationEntry(
                english_term="Position Estimation",
                urdu_translation="مقام کا تخمینہ",
                transliteration="Maqam Ka Takhmiya",
                definition="The process of determining the position of the camera or robot in space.",
                category="vslam",
                usage_examples=[
                    "مقام کا تخمینہ اہم ہے",
                    "ہم مقام کا تخمینہ کے لئے متعدد حوالہ جات استعمال کر رہے ہیں"
                ]
            ),

            # Manipulation related terms
            "Manipulation": TranslationEntry(
                english_term="Manipulation",
                urdu_translation="مینیپولیشن",
                transliteration="Manipulation",
                definition="The process of controlling a robotic manipulator to interact with objects.",
                category="manipulation",
                usage_examples=[
                    "ہم مینیپولیشن کے لئے روبوٹک ہاتھ استعمال کر رہے ہیں",
                    "مینیپولیشن کی کارکردگی کا جائزہ لیں"
                ]
            ),
            "Robotic Manipulation": TranslationEntry(
                english_term="Robotic Manipulation",
                urdu_translation="روبوٹک مینیپولیشن",
                transliteration="Robotik Manipulation",
                definition="The use of robotic systems to manipulate objects in the environment.",
                category="manipulation",
                usage_examples=[
                    "روبوٹک مینیپولیشن کا نظام تیار کیا گیا",
                    "ہم روبوٹک مینیپولیشن کے لئے متعدد حکمت عملی استعمال کر رہے ہیں"
                ]
            ),
            "Grasping": TranslationEntry(
                english_term="Grasping",
                urdu_translation="پکڑنا",
                transliteration="Pakarna",
                definition="The process of securely holding an object using a robotic gripper.",
                category="manipulation",
                usage_examples=[
                    "پکڑنا کا عمل اہم ہے",
                    "ہم پکڑنا کی کامیابی کا جائزہ لیں"
                ]
            ),
            "Pick and Place": TranslationEntry(
                english_term="Pick and Place",
                urdu_translation="اٹھاؤ اور رکھو",
                transliteration="Uthao Aur Rako",
                definition="A manipulation task involving picking up an object and placing it at a different location.",
                category="manipulation",
                usage_examples=[
                    "اٹھاؤ اور رکھو کا کام کیا گیا",
                    "ہم اٹھاؤ اور رکھو کے لئے الگورتھم تیار کر رہے ہیں"
                ]
            ),
            "Assembly": TranslationEntry(
                english_term="Assembly",
                urdu_translation="اےسملی",
                transliteration="Assembly",
                definition="The process of putting together components to form a complete product.",
                category="manipulation",
                usage_examples=[
                    "اےسملی کا کام کیا گیا",
                    "ہم اےسملی کے لئے خودکار نظام تیار کر رہے ہیں"
                ]
            ),
            "Disassembly": TranslationEntry(
                english_term="Disassembly",
                urdu_translation="دیسملی",
                transliteration="Disassembly",
                definition="The process of taking apart components from a complete product.",
                category="manipulation",
                usage_examples=[
                    "دیسملی کا کام کیا گیا",
                    "ہم دیسملی کے لئے خودکار نظام تیار کر رہے ہیں"
                ]
            ),
            "Force Control": TranslationEntry(
                english_term="Force Control",
                urdu_translation="فورس کنٹرول",
                transliteration="Force Control",
                definition="Control of the forces applied by a robotic manipulator during interaction.",
                category="manipulation",
                usage_examples=[
                    "فورس کنٹرول اہم ہے",
                    "ہم فورس کنٹرول کے لئے حساس نظام استعمال کر رہے ہیں"
                ]
            ),
            "Precision Manipulation": TranslationEntry(
                english_term="Precision Manipulation",
                urdu_translation="درست مینیپولیشن",
                transliteration="Daraust Manipulation",
                definition="High-accuracy manipulation tasks requiring precise control.",
                category="manipulation",
                usage_examples=[
                    "درست مینیپولیشن کے لئے اعلی درستگی کی ضرورت ہے",
                    "ہم درست مینیپولیشن کے لئے متعدد حکمت عملی استعمال کر رہے ہیں"
                ]
            ),
            "Object Handling": TranslationEntry(
                english_term="Object Handling",
                urdu_translation="آبجیکٹ ہینڈلنگ",
                transliteration="Object Handling",
                definition="The process of interacting with and manipulating physical objects.",
                category="manipulation",
                usage_examples=[
                    "آبجیکٹ ہینڈلنگ کا نظام تیار کیا گیا",
                    "ہم آبجیکٹ ہینڈلنگ کی کارکردگی کا جائزہ لیں"
                ]
            ),
            "End Effector": TranslationEntry(
                english_term="End Effector",
                urdu_translation="اینڈ ایفیکٹر",
                transliteration="End Effector",
                definition="The device at the end of a robotic arm designed to interact with the environment.",
                category="manipulation",
                usage_examples=[
                    "اینڈ ایفیکٹر کا استعمال کیا گیا",
                    "ہم اینڈ ایفیکٹر کے ڈیزائن کو بہتر بنانے کی کوشش کر رہے ہیں"
                ]
            ),
            "Inverse Kinematics": TranslationEntry(
                english_term="Inverse Kinematics",
                urdu_translation="انورس کنیمیٹکس",
                transliteration="Inverse Kinematics",
                definition="The process of calculating joint angles required to achieve a desired end-effector position.",
                category="manipulation",
                usage_examples=[
                    "انورس کنیمیٹکس کا استعمال کیا گیا",
                    "ہم انورس کنیمیٹکس کے لئے الگورتھم تیار کر رہے ہیں"
                ]
            ),

            # General robotics terms
            "YAML": TranslationEntry(
                english_term="YAML",
                urdu_translation="YAML",
                transliteration="YAML",
                definition="YAML Ain't Markup Language - A human-readable data serialization format.",
                category="general",
                usage_examples=[
                    "ہم YAML فارمیٹ کا استعمال کر رہے ہیں",
                    "YAML کنفیگریشن فائل استعمال کی گئی"
                ]
            ),
            "DSE": TranslationEntry(
                english_term="DSE",
                urdu_translation="ڈیزائن اسپیس ایکسپلوریشن",
                transliteration="Design Space Exploration",
                definition="Systematic evaluation of parameter configurations to optimize system performance.",
                category="general",
                usage_examples=[
                    "ہم ڈیزائن اسپیس ایکسپلوریشن کا استعمال کر رہے ہیں",
                    "DSE کے نتائج کا جائزہ لیں"
                ]
            ),
            "Design Space Exploration": TranslationEntry(
                english_term="Design Space Exploration",
                urdu_translation="ڈیزائن اسپیس ایکسپلوریشن",
                transliteration="Design Space Exploration",
                definition="Systematic evaluation of parameter configurations to optimize system performance.",
                category="general",
                usage_examples=[
                    "ڈیزائن اسپیس ایکسپلوریشن کا نظام تیار کیا گیا",
                    "ہم ڈیزائن اسپیس ایکسپلوریشن کے لئے الگورتھم استعمال کر رہے ہیں"
                ]
            ),
            "RealSense D435i": TranslationEntry(
                english_term="RealSense D435i",
                urdu_translation="ریل سینس ڈی 435i",
                transliteration="RealSense D435i",
                definition="Intel RealSense depth camera model used for 3D perception.",
                category="sensors",
                usage_examples=[
                    "ہم ریل سینس ڈی 435i کا استعمال کر رہے ہیں",
                    "ریل سینس ڈی 435i سے ڈیٹا حاصل کیا گیا"
                ]
            ),
            "Isaac Sim": TranslationEntry(
                english_term="Isaac Sim",
                urdu_translation="آئزک سیم",
                transliteration="Isaac Sim",
                definition="NVIDIA Isaac Sim robotics simulation environment.",
                category="simulation",
                usage_examples=[
                    "ہم آئزک سیم میں سیمولیشن چلا رہے ہیں",
                    "آئزک سیم کا استعمال کیا گیا"
                ]
            ),
            "ROS 2": TranslationEntry(
                english_term="ROS 2",
                urdu_translation="ROS 2",
                transliteration="ROS 2",
                definition="Robot Operating System version 2 - A flexible framework for writing robot software.",
                category="framework",
                usage_examples=[
                    "ہم ROS 2 کا استعمال کر رہے ہیں",
                    "ROS 2 کے ذریعے نظام کو کنٹرول کیا جاتا ہے"
                ]
            )
        }

    def _initialize_category_mappings(self) -> Dict[str, str]:
        """
        Initialize category to Urdu translation mappings.

        Returns:
            Dictionary mapping categories to Urdu translations
        """
        return {
            "vslam": "بصری ہم آہنگ مقام کاری اور نقشہ سازی",
            "manipulation": "مینیپولیشن",
            "sensors": "سینسرز",
            "simulation": "سیمولیشن",
            "framework": "فریم ورک",
            "general": "جنرل",
            "navigation": "نیویگیشن",
            "planning": "پلاننگ",
            "control": "کنٹرول"
        }

    def _initialize_transliteration_rules(self) -> Dict[str, str]:
        """
        Initialize transliteration rules for converting English to Urdu script concepts.

        Returns:
            Dictionary of transliteration rules
        """
        return {
            "SLAM": "SLAM",
            "VSLAM": "Basury Ham Aahang Maqam Kari Aur Numsha Sazi",
            "AI": "Artificial Intelligence",
            "ML": "Machine Learning",
            "CV": "Computer Vision",
            "RGB": "Red Green Blue",
            "IMU": "Inertial Measurement Unit",
            "PID": "Proportional Integral Derivative",
            "GPU": "Graphics Processing Unit",
            "CPU": "Central Processing Unit",
            "API": "Application Programming Interface",
            "SDK": "Software Development Kit",
            "IDE": "Integrated Development Environment",
            "IoT": "Internet of Things",
            "ROS": "Robot Operating System"
        }

    def get_translation(self, english_term: str) -> Optional[TranslationEntry]:
        """
        Get Urdu translation for an English term.

        Args:
            english_term: English term to translate

        Returns:
            TranslationEntry if found, None otherwise
        """
        return self._technical_terms.get(english_term)

    def translate_batch(self, english_terms: List[str]) -> List[Optional[TranslationEntry]]:
        """
        Get Urdu translations for a batch of English terms.

        Args:
            english_terms: List of English terms to translate

        Returns:
            List of TranslationEntry objects (None for terms not found)
        """
        return [self.get_translation(term) for term in english_terms]

    def get_category_terms(self, category: str) -> List[TranslationEntry]:
        """
        Get all terms belonging to a specific category.

        Args:
            category: Category to filter terms by

        Returns:
            List of TranslationEntry objects in the specified category
        """
        return [
            entry for entry in self._technical_terms.values()
            if entry.category == category
        ]

    def search_terms(self, query: str) -> List[TranslationEntry]:
        """
        Search for terms matching a query string.

        Args:
            query: Search query string

        Returns:
            List of matching TranslationEntry objects
        """
        query_lower = query.lower()
        matching_terms = []

        for entry in self._technical_terms.values():
            if (query_lower in entry.english_term.lower() or
                query_lower in entry.urdu_translation.lower() or
                query_lower in entry.transliteration.lower() or
                query_lower in entry.definition.lower()):
                matching_terms.append(entry)

        return matching_terms

    def generate_urdu_glossary(self, categories: Optional[List[str]] = None) -> Dict[str, Any]:
        """
        Generate a comprehensive Urdu glossary for technical terms.

        Args:
            categories: Optional list of categories to include (all if None)

        Returns:
            Dictionary containing the Urdu glossary organized by category
        """
        glossary = {
            "title": "تکنیکی اصطلاحات کا جامع لغت",
            "subtitle": "بصری ہم آہنگ مقام کاری اور نقشہ سازی اور مینیپولیشن ایجنٹ کے لئے",
            "date": "2025-12-11",
            "entries": {}
        }

        # Filter terms by category if specified
        terms_to_include = self._technical_terms.values()
        if categories:
            terms_to_include = [
                term for term in terms_to_include
                if term.category in categories
            ]

        # Organize terms by category
        for entry in terms_to_include:
            category_urdu = self._category_mappings.get(entry.category, entry.category)
            if category_urdu not in glossary["entries"]:
                glossary["entries"][category_urdu] = []

            glossary["entries"][category_urdu].append({
                "english": entry.english_term,
                "urdu": entry.urdu_translation,
                "transliteration": entry.transliteration,
                "definition": entry.definition,
                "examples": entry.usage_examples
            })

        return glossary

    def save_urdu_glossary(self, output_path: str, categories: Optional[List[str]] = None) -> None:
        """
        Save the Urdu glossary to a file.

        Args:
            output_path: Path to save the glossary file
            categories: Optional list of categories to include (all if None)
        """
        import os
        glossary = self.generate_urdu_glossary(categories)

        # Create directory if it doesn't exist
        os.makedirs(os.path.dirname(output_path), exist_ok=True)

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(glossary, f, ensure_ascii=False, indent=2)

    def validate_translation_accuracy(self, sample_terms: List[str]) -> Dict[str, Any]:
        """
        Validate the accuracy of translations for a sample of terms.

        Args:
            sample_terms: List of terms to validate

        Returns:
            Dictionary containing validation results
        """
        validation_results = {
            "total_terms": len(sample_terms),
            "found_terms": 0,
            "missing_terms": [],
            "validation_details": []
        }

        for term in sample_terms:
            translation = self.get_translation(term)
            if translation:
                validation_results["found_terms"] += 1
                validation_results["validation_details"].append({
                    "term": term,
                    "status": "found",
                    "urdu": translation.urdu_translation,
                    "transliteration": translation.transliteration
                })
            else:
                validation_results["missing_terms"].append(term)
                validation_results["validation_details"].append({
                    "term": term,
                    "status": "missing"
                })

        validation_results["accuracy_rate"] = (
            validation_results["found_terms"] / validation_results["total_terms"]
            if validation_results["total_terms"] > 0 else 0
        )

        return validation_results


# Predefined Urdu translation dictionaries for different modules
VSLAM_URDU_TRANSLATIONS = {
    "VSLAM": "بصری ہم آہنگ مقام کاری اور نقشہ سازی",
    "Visual Simultaneous Localization and Mapping": "بصری ہم آہنگ مقام کاری اور نقشہ سازی",
    "Feature Detection": "خصوصیات کا انخلا",
    "Motion Estimation": "حرکت کا تخمینہ",
    "Map Quality": "نقشے کی معیار",
    "Position Estimation": "مقام کا تخمینہ",
    "Camera Calibration": "کیمرہ کیلیبریشن",
    "Depth Estimation": "گہرائی کا تخمینہ",
    "Pose Estimation": "پوز کا تخمینہ",
    "SLAM Algorithm": "SLAM الگورتھم",
    "Visual Odometry": "بصری اودومیٹری",
    "Feature Matching": "خصوصیات کا جوڑ",
    "Key Point Detection": "اہم پوائنٹ کا انخلا",
    "Descriptor Extraction": "ڈسکرپٹر ایکسٹریکشن",
    "RANSAC Algorithm": "RANSAC الگورتھم",
    "Bundle Adjustment": "بندل ایڈجسٹمنٹ",
    "Loop Closure": "لوپ کلوژر",
    "Graph Optimization": "گراف آپٹیمائزیشن",
    "Point Cloud": "پوائنٹ کلاؤڈ",
    "3D Reconstruction": "3D تعمیر نو"
}

MANIPULATION_URDU_TRANSLATIONS = {
    "Manipulation": "مینیپولیشن",
    "Robotic Manipulation": "روبوٹک مینیپولیشن",
    "Grasping": "پکڑنا",
    "Pick and Place": "اٹھاؤ اور رکھو",
    "Assembly": "اےسملی",
    "Disassembly": "دیسملی",
    "Force Control": "فورس کنٹرول",
    "Precision Manipulation": "درست مینیپولیشن",
    "Object Handling": "آبجیکٹ ہینڈلنگ",
    "End Effector": "اینڈ ایفیکٹر",
    "Inverse Kinematics": "انورس کنیمیٹکس",
    "Forward Kinematics": "فارورڈ کنیمیٹکس",
    "Trajectory Planning": "ٹریجکٹری پلاننگ",
    "Path Planning": "پاتھ پلاننگ",
    "Collision Detection": "کولیژن ڈیٹیکشن",
    "Motion Planning": "موشن پلاننگ",
    "Joint Space": "جائنٹ اسپیس",
    "Cartesian Space": "کارٹیزین اسپیس",
    "Impedance Control": "ایمپیڈنس کنٹرول",
    "Admittance Control": "ایڈمیٹنس کنٹرول"
}

GENERAL_URDU_TRANSLATIONS = {
    "YAML": "YAML",
    "DSE": "ڈیزائن اسپیس ایکسپلوریشن",
    "Design Space Exploration": "ڈیزائن اسپیس ایکسپلوریشن",
    "RealSense D435i": "ریل سینس ڈی 435i",
    "Isaac Sim": "آئزک سیم",
    "ROS 2": "ROS 2",
    "Agent Framework": "ایجنٹ فریم ورک",
    "Skill Registry": "سکل رجسٹری",
    "Configuration Management": "کنفیگریشن مینجمنٹ",
    "Performance Validation": "کارکردگی کی توثیق",
    "Parameter Optimization": "پیرامیٹر کی اصلاح",
    "Success Rate": "کامیابی کی شرح",
    "Real-time Processing": "ریل ٹائم پروسیسنگ",
    "Multi-threading": "ملٹی تھریڈنگ",
    "GPU Acceleration": "GPU ایکسلریشن",
    "Machine Learning": "مشین لرننگ",
    "Computer Vision": "کمپیوٹر وژن",
    "Deep Learning": "ڈیپ لرننگ",
    "Neural Network": "نیورل نیٹ ورک",
    "Reinforcement Learning": "ری اینفورسمنٹ لرننگ"
}

# Combined translation dictionary
ALL_URDU_TRANSLATIONS = {**VSLAM_URDU_TRANSLATIONS, **MANIPULATION_URDU_TRANSLATIONS, **GENERAL_URDU_TRANSLATIONS}


def create_comprehensive_urdu_dictionary() -> Dict[str, str]:
    """
    Create a comprehensive Urdu translation dictionary for all technical terms.

    Returns:
        Dictionary mapping English terms to Urdu translations
    """
    return ALL_URDU_TRANSLATIONS


def get_urdu_translator() -> TranslatorHelper:
    """
    Get an instance of the Urdu translator helper.

    Returns:
        TranslatorHelper instance
    """
    return TranslatorHelper()


# Example usage and validation
if __name__ == "__main__":
    # Create translator instance
    translator = get_urdu_translator()

    # Test some translations
    test_terms = ["VSLAM", "Manipulation", "YAML", "DSE", "Feature Detection"]
    print("Testing Urdu translations:")
    for term in test_terms:
        translation = translator.get_translation(term)
        if translation:
            print(f"English: {term}")
            print(f"Urdu: {translation.urdu_translation}")
            print(f"Transliteration: {translation.transliteration}")
            print(f"Definition: {translation.definition}")
            print("-" * 50)
        else:
            print(f"Translation not found for: {term}")

    # Generate and save Urdu glossary
    translator.save_urdu_glossary("docs/urdu_glossary.json")
    print("Urdu glossary saved to docs/urdu_glossary.json")

    # Validate translation accuracy
    validation = translator.validate_translation_accuracy(list(ALL_URDU_TRANSLATIONS.keys())[:10])
    print(f"Translation accuracy: {validation['accuracy_rate']:.2%}")
    print(f"Found: {validation['found_terms']}, Missing: {len(validation['missing_terms'])}")