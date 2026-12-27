"""
===========================================================
AIOS Answer Synthesis Layer
core/synthesis/__init__.py
===========================================================

Phase 4 deterministic answer synthesis, source provenance
preservation, and tool-output attribution.
"""

from core.synthesis.synthesizer import AnswerSynthesizer, SynthesisResult

__all__ = ["AnswerSynthesizer", "SynthesisResult"]
