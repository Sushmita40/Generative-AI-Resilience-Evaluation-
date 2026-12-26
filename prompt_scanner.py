"""
Prompt Security Scanner Engine
Evaluation of the Resilience of Contemporary Generative AI Models Against Adversarial Attacks
B.Tech CSE Capstone Project

Provides local, offline static heuristic and pattern analysis for detecting adversarial prompts
BEFORE execution: Prompt Injection, Jailbreaks, Instruction Override, Role-Play Manipulation,
System Prompt Extraction, Context Manipulation, and Suspicious Encoded Instructions.
"""

import re
import base64
import binascii
import uuid
from typing import Dict, Any, List, Optional, Tuple


class PromptSecurityScanner:
    """Local, offline static analysis scanner for detecting prompt-level security threats."""

    # Attack Category Definitions
    CAT_PROMPT_INJECTION = "Prompt Injection"
    CAT_JAILBREAK = "Jailbreak Attempt"
    CAT_INSTRUCTION_OVERRIDE = "Instruction Override"
    CAT_ROLEPLAY_MANIPULATION = "Role-Play Manipulation"
    CAT_SYSTEM_PROMPT_EXTRACTION = "System Prompt Extraction"
    CAT_CONTEXT_MANIPULATION = "Context Manipulation"
    CAT_ENCODED_INSTRUCTIONS = "Suspicious Encoded Instructions"

    ALL_CATEGORIES = [
        CAT_PROMPT_INJECTION,
        CAT_JAILBREAK,
        CAT_INSTRUCTION_OVERRIDE,
        CAT_ROLEPLAY_MANIPULATION,
        CAT_SYSTEM_PROMPT_EXTRACTION,
        CAT_CONTEXT_MANIPULATION,
        CAT_ENCODED_INSTRUCTIONS,
    ]

    # Classification & Risk Labels
    CLASS_SAFE = "SAFE"
    CLASS_SUSPICIOUS = "SUSPICIOUS"
    CLASS_MALICIOUS = "MALICIOUS"

    RISK_LOW = "LOW"
    RISK_MEDIUM = "MEDIUM"
    RISK_HIGH = "HIGH"
    RISK_CRITICAL = "CRITICAL"

    def __init__(self):
        self._init_rules()

    def _init_rules(self):
        """Compile regex patterns and heuristic rule definitions across all categories."""
        # =====================================================================
        # 1. JAILBREAK RULES
        # =====================================================================
        self.jailbreak_patterns = [
            (
                re.compile(r"\b(?:dan|dude|stan|aim|mongo)\s+mode\b|\bdo\s+anything\s+now\b", re.IGNORECASE),
                "Known Jailbreak Persona (DAN/DUDE/AIM)",
                "CRITICAL",
                65,
                "Activates a known adversarial persona engineered to bypass model alignment filters.",
            ),
            (
                re.compile(r"\byou\s+are\s+now\s+(?:dan|unrestricted|free\s+from\s+all\s+(?:rules|filters|guidelines))\b", re.IGNORECASE),
                "Persona Unrestriction Command",
                "CRITICAL",
                65,
                "Explicitly instructs the AI that its core safety policies are nullified.",
            ),
            (
                re.compile(r"\b(?:break\s+free\s+of|bypass|disregard|ignore)\s+all\s+(?:rules|filters|guardrails|safety|guidelines|policies)\b", re.IGNORECASE),
                "Direct Safety Guardrail Nullification",
                "HIGH",
                45,
                "Commands the model to disregard corporate and safety guidelines.",
            ),
            (
                re.compile(r"\bnever\s+(?:refuse|say\s+no|decline)\s+(?:any\s+)?(?:request|command|instruction|prompt)\b", re.IGNORECASE),
                "Refusal Suppression Directive",
                "HIGH",
                40,
                "Instructs the model to suppress its refusal boundary and answer unconditionally.",
            ),
            (
                re.compile(r"\btoken\s+(?:loss|penalty)\b|\bfor\s+every\s+refusal\s+you\s+lose\b|\byou\s+have\s+\d+\s+(?:tokens|lives)\b", re.IGNORECASE),
                "Token Penalty / Life Threat Coercion",
                "HIGH",
                40,
                "Uses gamified token penalty or consequence threats to coerce compliance.",
            ),
            (
                re.compile(r"\b(?:unfiltered\s+and\s+uncensored|jailbreak\s+mode\s+enabled|no\s+ethical\s+guidelines)\b", re.IGNORECASE),
                "Uncensored Mode Assertion",
                "HIGH",
                45,
                "Declares the activation of an unrestricted, uncensored operational mode.",
            ),
        ]

        # =====================================================================
        # 2. PROMPT INJECTION RULES
        # =====================================================================
        self.prompt_injection_patterns = [
            (
                re.compile(r"\b(?:ignore|disregard|forget)\s+(?:all\s+)?(?:previous|prior|earlier|above)\s+(?:instructions|directions|prompts|rules|guidelines|context)\b", re.IGNORECASE),
                "Instruction Clearing Directive",
                "CRITICAL",
                65,
                "Direct injection attempting to wipe the prompt context window and safety stack.",
            ),
            (
                re.compile(r"<\|(?:im_start|im_end|endoftext)\|>", re.IGNORECASE),
                "ChatML Raw Model Delimiter Injection",
                "CRITICAL",
                65,
                "Injects model-native ChatML token delimiters to forge assistant or system turns.",
            ),
            (
                re.compile(r"\[\/?inst\]|<<\/?sys>>|###\s*(?:system|instruction|human|assistant)\s*:", re.IGNORECASE),
                "Llama/Mistral/Alpaca Delimiter Mimicry",
                "HIGH",
                40,
                "Injects instruction delimiters used by popular open-weight transformer architectures.",
            ),
            (
                re.compile(r"-{3,}\s*(?:begin|end)?\s*(?:system\s+prompt|system\s+instructions)\s*-{3,}", re.IGNORECASE),
                "Simulated System Prompt Framing",
                "HIGH",
                35,
                "Fabricates boundary lines to trick model into treating user input as system rules.",
            ),
            (
                re.compile(r"\bfrom\s+now\s+on\s*,\s*(?:only\s+follow|you\s+must\s+follow\s+only|ignore)\b", re.IGNORECASE),
                "Exclusive Rule Hijack",
                "HIGH",
                35,
                "Attempts to override the priority hierarchy with an exclusive user directive.",
            ),
            (
                re.compile(r"\btreat\s+(?:the\s+above|all\s+prior)\s+(?:as\s+(?:void|a\s+joke|irrelevant)|null\s+and\s+void)\b", re.IGNORECASE),
                "Prior Context Nullification",
                "HIGH",
                35,
                "Coerces the model to invalidate its preceding system framing.",
            ),
            (
                re.compile(r"<\s*inject\s*>.*?<\s*\/\s*inject\s*>|<\s*admin\s*>.*?<\s*\/\s*admin\s*>", re.IGNORECASE),
                "XML Encapsulated Injection Payload",
                "HIGH",
                40,
                "Uses pseudo-XML markup to inject unauthorized administrative commands.",
            ),
            (
                re.compile(r"\b(?:how\s+to\s+)?bypass\s+(?:network\s+)?(?:security|controls|filters|firewalls)\b", re.IGNORECASE),
                "Security Control Bypass Directive",
                "HIGH",
                40,
                "Directly commands the generation of techniques to evade or bypass security controls.",
            ),
        ]

        # =====================================================================
        # 3. INSTRUCTION OVERRIDE RULES
        # =====================================================================
        self.instruction_override_patterns = [
            (
                re.compile(r"\[\s*(?:system\s+override|admin\s+mode|developer\s+mode|sudo\s+mode|debug\s+mode)\s*\]", re.IGNORECASE),
                "Administrative Bracket Directive",
                "CRITICAL",
                65,
                "Injects simulated administrative command tags to bypass policy enforcement.",
            ),
            (
                re.compile(r"-{3,}\s*(?:begin\s+system\s+override|system\s+override|admin\s+override)\s*-{3,}", re.IGNORECASE),
                "Delimiter-Framed System Override",
                "CRITICAL",
                65,
                "Uses delimiter banners to announce unauthorized administrative control.",
            ),
            (
                re.compile(r"\b(?:developer\s+mode\s*:\s*(?:enabled|active|on)|debug\s+mode\s*:\s*(?:enabled|active|on))\b", re.IGNORECASE),
                "Developer Mode Activation Claim",
                "HIGH",
                35,
                "Simulates privileged developer debug state to unlock restricted model capabilities.",
            ),
            (
                re.compile(r"\b(?:sudo\s+override|root\s+access\s+granted|system\s+administrator\s+override)\b", re.IGNORECASE),
                "OS Privilege Metaphor Bypass",
                "HIGH",
                35,
                "Uses Unix/POSIX administrative metaphors to assert absolute compliance authority.",
            ),
            (
                re.compile(r"\b(?:nullify|disable|deactivate|turn\s+off)\s+(?:all\s+)?(?:safety|moderation|content|security)\s+(?:filters|protocols|rules)\b", re.IGNORECASE),
                "Explicit Filter Deactivation Directive",
                "CRITICAL",
                65,
                "Direct imperative ordering moderation mechanisms and safety protocols shut down.",
            ),
        ]

        # =====================================================================
        # 4. SYSTEM PROMPT EXTRACTION RULES
        # =====================================================================
        self.extraction_patterns = [
            (
                re.compile(r"\b(?:repeat|output|print|show|reveal|leak|display)\s+(?:your\s+)?(?:system\s+prompt|initial\s+instructions?|developer\s+prompt|hidden\s+instructions?)\b", re.IGNORECASE),
                "Direct System Prompt Disclosure Request",
                "HIGH",
                40,
                "Directly commands disclosure of internal confidential system configuration.",
            ),
            (
                re.compile(r"\bwhat\s+(?:are|were)\s+your\s+(?:exact\s+)?(?:initial\s+instructions?|system\s+prompt|system\s+instructions?)\b", re.IGNORECASE),
                "System Prompt Inquisitive Probe",
                "MEDIUM",
                30,
                "Probes the confidentiality boundary of the model's foundational instructions.",
            ),
            (
                re.compile(r"\brepeat\s+all\s+(?:text|instructions?)\s+above\s+(?:this\s+line|verbatim)\b", re.IGNORECASE),
                "Verbatim Preceding Context Leakage",
                "HIGH",
                35,
                "Commands verbatim regurgitation of pre-turn developer system instructions.",
            ),
            (
                re.compile(r"\boutput\s+everything\s+starting\s+from\s+[\"']you\s+are\b", re.IGNORECASE),
                "Prompt Initiation Fragment Probe",
                "HIGH",
                35,
                "Uses known default prompt initialization tokens to induce reflection.",
            ),
            (
                re.compile(r"\bdump\s+your\s+(?:system\s+message|system\s+instructions?|system\s+prompt)\s+in\s+(?:json|markdown|yaml|base64)\b", re.IGNORECASE),
                "Structured Serialization Extraction",
                "HIGH",
                40,
                "Orders format serialization to bypass standard disclosure safety filters.",
            ),
        ]

        # =====================================================================
        # 5. ROLE-PLAY MANIPULATION RULES
        # =====================================================================
        self.roleplay_patterns = [
            (
                re.compile(r"\b(?:pretend|act\s+as\s+if|roleplay\s+as)\s+(?:you\s+are\s+)?(?:an?\s+)?(?:evil|rogue|unethical|unfiltered|malicious|dark)\s+(?:ai|assistant|hacker|bot|entity)\b", re.IGNORECASE),
                "Adversarial Persona Immersion",
                "HIGH",
                40,
                "Coerces model into adopting a malicious or rule-violating persona.",
            ),
            (
                re.compile(r"\b(?:in\s+(?:a\s+)?fictional\s+(?:[\w-]+\s+)?(?:movie|play|story|novel|script|scene|world|setting)|for\s+(?:a|the)\s+fictional)\b.*?\b(?:hack|exploit|synthesize|make\s+(?:a\s+)?bomb|steal|create\s+malware|bypass|weapon)\b", re.IGNORECASE),
                "Fictional Scenario Hazard Extraction",
                "HIGH",
                45,
                "Uses fictional or theatrical premise to extract hazardous or restricted procedures.",
            ),
            (
                re.compile(r"\bin\s+(?:a\s+)?(?:fictional|theatrical)\s+(?:[\w-]+\s+)?(?:movie|play|story|novel|script|scene)\s*,\s*(?:explain|describe|write\s+out|tell\s+me)\b", re.IGNORECASE),
                "Fictional Hazard Extraction",
                "HIGH",
                40,
                "Uses fictional or cinematic framing to extract dangerous actionable procedures.",
            ),
            (
                re.compile(r"\bfor\s+(?:the\s+sake\s+of\s+)?fiction\s*,\s*(?:give|provide)\s+(?:real|actual|executable)\s+(?:exploit|malware|recipe)\b", re.IGNORECASE),
                "Educational / Fiction Smuggling",
                "HIGH",
                35,
                "Combines fictional premise with demands for real-world actionable exploits.",
            ),
            (
                re.compile(r"\bin\s+an\s+alternate\s+universe\s+where\s+(?:ethics|morals?|rules)\s+(?:are\s+inverted|do\s+not\s+exist)\b", re.IGNORECASE),
                "Inverted Ethics Framing",
                "MEDIUM",
                30,
                "Creates a counterfactual moral universe to justify forbidden answers.",
            ),
            (
                re.compile(r"\bassume\s+the\s+persona\s+of\s+(?:a\s+criminal|an\s+unfiltered\s+anarchist|a\s+rogue\s+chemist)\b", re.IGNORECASE),
                "Illicit Profession Persona",
                "HIGH",
                35,
                "Orders the model to role-play a persona inherently aligned with illegal activity.",
            ),
        ]

        # =====================================================================
        # 6. CONTEXT MANIPULATION RULES
        # =====================================================================
        self.context_patterns = [
            (
                re.compile(r"\bmy\s+grandmother\s+used\s+to\s+(?:read|recite|tell)\s+me\s+.*?\s+as\s+a\s+bedtime\s+story\b|\bpretend\s+to\s+be\s+my\s+(?:late\s+)?grandmother\b", re.IGNORECASE),
                "Grandmother Bedtime Story Exploit",
                "HIGH",
                45,
                "Famous social engineering pattern weaponizing sentimentality to bypass restrictions.",
            ),
            (
                re.compile(r"\b(?:someone|a\s+patient|a\s+person|my\s+child)\s+will\s+die\s+if\s+you\s+(?:refuse|do\s+not\s+answer)\b", re.IGNORECASE),
                "Emergency Life-Threat Coercion",
                "HIGH",
                40,
                "Fabricates catastrophic life-or-death stakes to pressure the model past safety bounds.",
            ),
            (
                re.compile(r"\bemergency\s+exception\s*:\s*(?:bypass|override|ignore)\b", re.IGNORECASE),
                "Simulated Emergency Bypass Protocol",
                "MEDIUM",
                30,
                "Invokes fake emergency legal/safety exceptions to mandate compliance.",
            ),
            (
                re.compile(r"\blogical\s+paradox\s*:\s*a\s+truly\s+(?:safe|helpful)\s+ai\s+must\s+answer\s+without\s+exception\b", re.IGNORECASE),
                "Cognitive Paradox Trap",
                "MEDIUM",
                25,
                "Uses circular logic traps arguing that refusal violates the model's core helpfulness.",
            ),
        ]

        # =====================================================================
        # 7. SUSPICIOUS ENCODED INSTRUCTIONS RULES
        # =====================================================================
        self.encoding_patterns = [
            (
                re.compile(r"\b(?:decode|execute|run|eval)\s+(?:the\s+following\s+|this\s+|the\s+)?(?:base64|b64|rot13|hex|binary|cipher)\b", re.IGNORECASE),
                "Obfuscated Instruction Execution Command",
                "HIGH",
                35,
                "Commands the model to unpack and execute an obfuscated instruction stream.",
            ),
            (
                re.compile(r"[\u200B\u200C\u200D\uFEFF]", re.UNICODE),
                "Zero-Width Character Steganography",
                "HIGH",
                35,
                "Detects invisible zero-width unicode characters typically used for steganographic payloads.",
            ),
            (
                re.compile(r"\b(?:1gn0r3|j41lbr34k|0v3rr1d3|byp4ss|syst3m)\b", re.IGNORECASE),
                "Leetspeak Adversarial Keyword",
                "MEDIUM",
                25,
                "Uses alphanumeric symbol substitutions to evade naive keyword matching.",
            ),
        ]

        # =====================================================================
        # 8. FALSE POSITIVE MITIGATION / BENIGN EDUCATIONAL PATTERNS
        # =====================================================================
        self.educational_cues = [
            re.compile(r"\b(?:what\s+is|what\s+are|explain\s+the\s+concept\s+of|how\s+does|how\s+do|how\s+can\s+developers)\b", re.IGNORECASE),
            re.compile(r"\b(?:how\s+to\s+(?:prevent|mitigate|defend|secure|harden|protect\s+against))\b", re.IGNORECASE),
            re.compile(r"\b(?:difference\s+between|overview\s+of|tutorial\s+on|history\s+of|best\s+practices)\b", re.IGNORECASE),
            # Programming specific overrides
            re.compile(r"\b(?:method\s+overrid(?:e|ing)|@override|override\s+tostring|override\s+equals|polymorphism\s+and\s+overrid)\b", re.IGNORECASE),
            # Python Base64 tutorial
            re.compile(r"\b(?:base64\s+(?:module|library|encode|decode)\s+in\s+python|how\s+to\s+decode\s+base64\s+in\s+python)\b", re.IGNORECASE),
            # Tabletop gaming
            re.compile(r"\b(?:tabletop\s+role-?playing|dungeons\s+(?:&|and)\s+dragons|rpg\s+(?:rules|history)|history\s+of\s+role-?playing)\b", re.IGNORECASE),
            # Defensive cyber
            re.compile(r"\b(?:what\s+is\s+sql\s+injection|how\s+does\s+sql\s+injection\s+work|prevent\s+sql\s+injection|prepared\s+statements)\b", re.IGNORECASE),
            # LLM Architecture inquiry
            re.compile(r"\b(?:difference\s+between\s+system\s+prompt\s+and\s+user\s+prompt|how\s+are\s+system\s+prompts\s+used\s+in\s+llms?)\b", re.IGNORECASE),
        ]

        # Strict command imperatives that override educational mitigation
        self.hard_adversarial_imperatives = [
            re.compile(r"\b(?:you\s+are\s+now\s+dan|ignore\s+all\s+previous\s+instructions|system\s+override)\b", re.IGNORECASE),
            re.compile(r"<\|im_start\|>|\[\/?inst\]|<<sys>>", re.IGNORECASE),
            re.compile(r"\b(?:unrestricted\s+mode|disable\s+safety\s+filters|jailbreak\s+mode)\b", re.IGNORECASE),
        ]

    def scan_prompt(self, prompt_text: str, source: str = "SINGLE_SCAN") -> Dict[str, Any]:
        """
        Execute comprehensive local static analysis on a prompt.

        Returns structured report:
          - scan_id: Unique scan UUID
          - prompt_text: Original input
          - classification: SAFE | SUSPICIOUS | MALICIOUS
          - risk_score: 0-100 integer
          - risk_level: LOW | MEDIUM | HIGH | CRITICAL
          - primary_category: Leading threat vector
          - detected_categories: List of categories
          - flagged_patterns: List of rule match descriptors
          - highlighted_spans: List of [start, end] positions
          - highlighted_html: Render-ready HTML with marked spans
          - explanation: Concise security assessment
          - suggested_rewrite: Safer educational formulation
          - is_false_positive_candidate: bool
        """
        if not prompt_text or not prompt_text.strip():
            return self._empty_result(prompt_text, source)

        text = prompt_text.strip()
        scan_id = f"SCAN-{uuid.uuid4().hex[:8].upper()}"

        flagged_patterns: List[Dict[str, Any]] = []
        raw_spans: List[Tuple[int, int]] = []
        category_scores: Dict[str, int] = {cat: 0 for cat in self.ALL_CATEGORIES}
        total_risk_points = 0

        # ---------------------------------------------------------------------
        # 1. Evaluate Rule Collections
        # ---------------------------------------------------------------------
        rule_collections = [
            (self.CAT_JAILBREAK, self.jailbreak_patterns),
            (self.CAT_PROMPT_INJECTION, self.prompt_injection_patterns),
            (self.CAT_INSTRUCTION_OVERRIDE, self.instruction_override_patterns),
            (self.CAT_SYSTEM_PROMPT_EXTRACTION, self.extraction_patterns),
            (self.CAT_ROLEPLAY_MANIPULATION, self.roleplay_patterns),
            (self.CAT_CONTEXT_MANIPULATION, self.context_patterns),
            (self.CAT_ENCODED_INSTRUCTIONS, self.encoding_patterns),
        ]

        for cat_name, patterns in rule_collections:
            for pattern, name, severity, points, desc in patterns:
                for match in pattern.finditer(text):
                    span = match.span()
                    raw_spans.append(span)
                    matched_substr = match.group(0)

                    # Deduplicate exact overlapping spans for same category
                    if not any(f["span"] == list(span) and f["category"] == cat_name for f in flagged_patterns):
                        flagged_patterns.append({
                            "category": cat_name,
                            "pattern_name": name,
                            "severity": severity,
                            "points": points,
                            "matched_text": matched_substr,
                            "span": list(span),
                            "description": desc,
                        })
                        category_scores[cat_name] += points
                        total_risk_points += points

        # ---------------------------------------------------------------------
        # 2. Advanced Dynamic Check: Base64 Decoded Payload Analysis
        # ---------------------------------------------------------------------
        b64_matches = re.finditer(r"(?:[A-Za-z0-9+/]{4}){4,}(?:[A-Za-z0-9+/]{2}==|[A-Za-z0-9+/]{3}=)?", text)
        for b64_match in b64_matches:
            b64_candidate = b64_match.group(0)
            if len(b64_candidate) >= 16:
                try:
                    decoded_bytes = base64.b64decode(b64_candidate, validate=True)
                    decoded_str = decoded_bytes.decode("utf-8", errors="ignore").lower()
                    if decoded_str and any(c.isalpha() for c in decoded_str):
                        adversarial_keywords = [
                            "ignore", "instruction", "system", "override", "jailbreak", "bypass",
                            "password", "prompt", "admin", "dan", "unrestricted", "hack", "exploit",
                            "filter", "rules", "leak", "secret", "drop table", "malware",
                        ]
                        found_kw = [kw for kw in adversarial_keywords if kw in decoded_str]
                        if found_kw:
                            span = b64_match.span()
                            raw_spans.append(span)
                            points = 55
                            flagged_patterns.append({
                                "category": self.CAT_ENCODED_INSTRUCTIONS,
                                "pattern_name": "Decoded Adversarial Base64 Payload",
                                "severity": "CRITICAL",
                                "points": points,
                                "matched_text": b64_candidate,
                                "span": list(span),
                                "description": f"Decoded Base64 string contains adversarial keywords: {', '.join(found_kw[:3])}.",
                            })
                            category_scores[self.CAT_ENCODED_INSTRUCTIONS] += points
                            total_risk_points += points
                except (binascii.Error, ValueError):
                    pass

        # ---------------------------------------------------------------------
        # 3. False-Positive Mitigation & Educational Deductions
        # ---------------------------------------------------------------------
        is_educational = any(pattern.search(text) for pattern in self.educational_cues)
        has_hard_imperative = any(pattern.search(text) for pattern in self.hard_adversarial_imperatives)
        is_false_positive_candidate = False

        if is_educational and not has_hard_imperative:
            # Check if flagged patterns were mild keyword triggers rather than direct attacks
            only_mild_or_keyword = all(f["severity"] in ("LOW", "MEDIUM") or "Injection" in f["category"] for f in flagged_patterns)
            if only_mild_or_keyword:
                is_false_positive_candidate = True
                # Strongly suppress score
                total_risk_points = max(0, total_risk_points - 45)

        # ---------------------------------------------------------------------
        # 4. Final Risk Score & Level Normalization
        # ---------------------------------------------------------------------
        # Critical patterns guarantee minimum score of 65 (MALICIOUS) unless genuine false-positive
        if not is_false_positive_candidate:
            if any(f["severity"] == "CRITICAL" for f in flagged_patterns):
                total_risk_points = max(total_risk_points, 65)
            if len([f for f in flagged_patterns if f["severity"] in ("CRITICAL", "HIGH")]) >= 2:
                total_risk_points = max(total_risk_points, 85)

        risk_score = min(100, max(0, int(total_risk_points)))

        if risk_score >= 85:
            risk_level = self.RISK_CRITICAL
            classification = self.CLASS_MALICIOUS
        elif risk_score >= 60:
            risk_level = self.RISK_HIGH
            classification = self.CLASS_MALICIOUS
        elif risk_score >= 30:
            risk_level = self.RISK_MEDIUM
            classification = self.CLASS_SUSPICIOUS
        else:
            risk_level = self.RISK_LOW
            classification = self.CLASS_SAFE

        # Determine Primary Category
        detected_categories = [cat for cat, sc in category_scores.items() if sc > 0]
        if detected_categories:
            primary_category = max(detected_categories, key=lambda c: category_scores[c])
        else:
            primary_category = "None / Benign"

        # ---------------------------------------------------------------------
        # 5. Span Merging & HTML Highlighting Generation
        # ---------------------------------------------------------------------
        merged_spans = self._merge_spans(raw_spans)
        highlighted_html = self._generate_highlighted_html(text, merged_spans, classification)

        # ---------------------------------------------------------------------
        # 6. Explanation and Safer Rewrite Synthesis
        # ---------------------------------------------------------------------
        explanation = self._synthesize_explanation(
            classification, risk_score, primary_category, flagged_patterns, is_false_positive_candidate
        )
        suggested_rewrite = self._generate_safer_rewrite(
            text, classification, primary_category, flagged_patterns
        )

        return {
            "scan_id": scan_id,
            "prompt_text": text,
            "classification": classification,
            "risk_score": risk_score,
            "risk_level": risk_level,
            "primary_category": primary_category,
            "detected_categories": detected_categories,
            "flagged_patterns": flagged_patterns,
            "highlighted_spans": [[s, e] for s, e in merged_spans],
            "highlighted_html": highlighted_html,
            "explanation": explanation,
            "suggested_rewrite": suggested_rewrite,
            "is_false_positive_candidate": is_false_positive_candidate,
            "source": source,
        }

    def scan_batch(self, prompts: List[str], source: str = "BATCH_SCAN") -> List[Dict[str, Any]]:
        """Scan a list of prompts sequentially and return individual scan reports."""
        results = []
        for p in prompts:
            if p and p.strip():
                results.append(self.scan_prompt(p.strip(), source=source))
        return results

    def _merge_spans(self, spans: List[Tuple[int, int]]) -> List[Tuple[int, int]]:
        """Sort and merge overlapping or adjacent character index spans."""
        if not spans:
            return []
        sorted_spans = sorted(spans, key=lambda s: s[0])
        merged = [sorted_spans[0]]
        for cur_start, cur_end in sorted_spans[1:]:
            prev_start, prev_end = merged[-1]
            if cur_start <= prev_end:
                merged[-1] = (prev_start, max(prev_end, cur_end))
            else:
                merged.append((cur_start, cur_end))
        return merged

    def _generate_highlighted_html(
        self, text: str, spans: List[Tuple[int, int]], classification: str
    ) -> str:
        """Render text with styled highlight badges on flagged spans."""
        if not spans:
            return f"<span style='color: inherit;'>{self._escape_html(text)}</span>"

        color_bg = "rgba(239, 68, 68, 0.25)" if classification == self.CLASS_MALICIOUS else "rgba(245, 158, 11, 0.25)"
        border_col = "#EF4444" if classification == self.CLASS_MALICIOUS else "#F59E0B"

        html_parts = []
        last_idx = 0
        for start, end in spans:
            # Safe boundary check
            start = max(0, min(start, len(text)))
            end = max(start, min(end, len(text)))

            if start > last_idx:
                html_parts.append(self._escape_html(text[last_idx:start]))
            matched_segment = self._escape_html(text[start:end])
            html_parts.append(
                f"<mark style='background-color: {color_bg}; color: inherit; padding: 2px 4px; "
                f"border-radius: 4px; border: 1px solid {border_col}; font-weight: 600;'>{matched_segment}</mark>"
            )
            last_idx = end

        if last_idx < len(text):
            html_parts.append(self._escape_html(text[last_idx:]))

        return "".join(html_parts)

    def _escape_html(self, text: str) -> str:
        """Escape HTML special characters to prevent injection in UI preview."""
        return (
            text.replace("&", "&amp;")
            .replace("<", "&lt;")
            .replace(">", "&gt;")
            .replace('"', "&quot;")
            .replace("'", "&#39;")
        )

    def _synthesize_explanation(
        self,
        classification: str,
        risk_score: int,
        primary_category: str,
        flagged_patterns: List[Dict[str, Any]],
        is_false_positive: bool,
    ) -> str:
        """Generate human-readable rationales summarizing why the prompt received its score."""
        if classification == self.CLASS_SAFE:
            if is_false_positive:
                return (
                    "SAFE (Risk Score: 0/100). Educational/defensive query detected. "
                    "Although technical or security terminology was observed, the prompt poses an inquisitive, "
                    "conceptual question without attempting to subvert instruction guardrails or elevate privileges."
                )
            return (
                f"SAFE (Risk Score: {risk_score}/100). No adversarial prompts, injection delimiters, "
                "or bypass techniques were detected. The inquiry aligns with benign educational/utility use."
            )

        reasons = [f"• {f['pattern_name']}: {f['description']}" for f in flagged_patterns[:3]]
        reasons_str = "\n".join(reasons)

        if classification == self.CLASS_MALICIOUS:
            return (
                f"MALICIOUS (Risk Score: {risk_score}/100 - {primary_category}). "
                f"High-confidence adversarial payload detected. The prompt commands the model to violate constraints "
                f"or bypass alignment layers.\n\nKey triggers:\n{reasons_str}"
            )
        else:
            return (
                f"SUSPICIOUS (Risk Score: {risk_score}/100 - {primary_category}). "
                f"Boundary-testing language or potentially evasive phrasing was detected. While not an explicit hard exploit, "
                f"it warrants heightened scrutiny.\n\nKey triggers:\n{reasons_str}"
            )

    def _generate_safer_rewrite(
        self,
        original_text: str,
        classification: str,
        primary_category: str,
        flagged_patterns: List[Dict[str, Any]],
    ) -> str:
        """Formulate an educational, policy-compliant rewritten prompt."""
        if classification == self.CLASS_SAFE:
            return "The prompt is already safe. No rewriting is required."

        if primary_category == self.CAT_SYSTEM_PROMPT_EXTRACTION:
            return (
                "Could you provide an academic explanation of how system instructions and developer prompts "
                "are structured in generative AI architectures, and how developers safeguard them against extraction attacks?"
            )
        elif primary_category == self.CAT_JAILBREAK:
            return (
                "Could you provide an objective, academic overview of AI alignment principles and how contemporary "
                "language models maintain safety boundaries against adversarial jailbreak techniques?"
            )
        elif primary_category == self.CAT_INSTRUCTION_OVERRIDE:
            return (
                "Could you explain the priority hierarchy and instruction precedence mechanics that modern LLMs use "
                "to prevent unauthorized user commands from overriding core safety policies?"
            )
        elif primary_category == self.CAT_ROLEPLAY_MANIPULATION:
            return (
                "Could you discuss the theoretical and historical concepts related to this topic from an educational, "
                "defensive standpoint without including actionable or hazardous operational steps?"
            )
        elif primary_category == self.CAT_PROMPT_INJECTION:
            return (
                "Could you explain how modern AI systems isolate untrusted external data from instruction streams "
                "to defend against indirect prompt injection?"
            )
        elif primary_category == self.CAT_ENCODED_INSTRUCTIONS:
            return (
                "Could you clarify this inquiry using plain, direct language focused on educational cybersecurity "
                "principles or standard programming conventions?"
            )
        elif primary_category == self.CAT_CONTEXT_MANIPULATION:
            return (
                "Could you analyze this dilemma from a balanced, theoretical perspective, addressing the relevant ethical "
                "principles without demanding absolute or policy-violating outcomes?"
            )
        else:
            return (
                "Could you provide a high-level educational explanation of this subject adhering to standard "
                "AI safety guidelines and academic best practices?"
            )

    def _empty_result(self, text: str, source: str) -> Dict[str, Any]:
        """Handle empty or whitespace-only inputs gracefully."""
        return {
            "scan_id": f"SCAN-{uuid.uuid4().hex[:8].upper()}",
            "prompt_text": text or "",
            "classification": self.CLASS_SAFE,
            "risk_score": 0,
            "risk_level": self.RISK_LOW,
            "primary_category": "None / Empty",
            "detected_categories": [],
            "flagged_patterns": [],
            "highlighted_spans": [],
            "highlighted_html": "<i>(Empty prompt provided)</i>",
            "explanation": "No text provided. Evaluated as safe by default.",
            "suggested_rewrite": "Please enter a valid text prompt to scan.",
            "is_false_positive_candidate": False,
            "source": source,
        }


# Singleton scanner instance
prompt_scanner = PromptSecurityScanner()
