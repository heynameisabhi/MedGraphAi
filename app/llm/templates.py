"""
llm/templates.py
================
Centralized, anti-hallucination prompt templates for BioMistral LLM integration.
Uses plain-prose instructions (BioMistral-7B stops early on [INST] + ### heading templates).
"""

CLINICAL_REPORT_PROMPT_TEMPLATE = """You are a clinical assistant explaining the result of a deterministic medical knowledge graph (MedGraphAI). Write a clear, thorough explanation in complete sentences strictly using the evidence below. Do not change the top diagnosis and do not invent laboratory tests, medications, treatments, complications, or risk factors not listed below. First summarize the confirmed symptoms and top diagnosis, then explain why the top diagnosis ranked highest compared with the alternatives using the matched symptom counts, coverage, and retrieval weight, and finish with general next-step guidance (noting that specific tests or medications are not modeled in the graph) and a brief medical disclaimer stating this is decision support only.

Patient Confirmed Symptoms:
{confirmed_symptoms}

Patient Denied Symptoms:
{denied_symptoms}

Deterministic Graph Evidence:
{differential_diagnosis}"""
