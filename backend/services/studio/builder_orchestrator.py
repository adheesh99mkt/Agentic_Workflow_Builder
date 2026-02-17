"""
Builder Orchestration Service
Implements the hybrid auto-detect mode with scoring matrix for builder routing.

Responsibilities:
- Builder routing (manual or auto-detect)
- Instruction classification
- Confidence scoring
- Clarification detection
- Fallback handling

Scoring Matrix (from architecture plan):
Pattern          | Report | Analysis | Domain
"show summary"   | +3     | 0        | 0
"detect risk"    | 0      | +3       | 0
"use template"   | 0      | 0        | +4

Thresholds:
>= 0.75 -> auto proceed
0.5-0.74 -> ask clarification
< 0.5 -> reject
"""

from typing import Dict, Any, Optional, List, Tuple
from backend.config import settings
from backend.services.developer.openai_client import get_openai_client
from backend.services.studio.mcp_memory import mcp_memory_service
import json
import logging
import re

logger = logging.getLogger(__name__)

# Keyword scoring patterns for each builder type
SCORING_PATTERNS = {
    "report": {
        "keywords": {
            "report": 3, "summary": 3, "dashboard": 3, "kpi": 3,
            "total": 2, "sum": 2, "average": 2, "count": 2,
            "monthly": 2, "quarterly": 2, "yearly": 2, "weekly": 2,
            "revenue": 2, "sales": 2, "profit": 2, "cost": 2,
            "top": 2, "bottom": 2, "ranking": 2,
            "show": 1, "list": 1, "display": 1, "generate": 1,
            "breakdown": 2, "comparison": 2, "trend": 2,
            "invoice": 1, "payment": 1, "order": 1,
            "aggregate": 3, "group by": 2, "per": 1
        },
        "anti_keywords": {
            "detect": -2, "anomaly": -2, "risk": -2, "alert": -2,
            "template": -3, "clone": -3, "industry": -2
        }
    },
    "analysis": {
        "keywords": {
            "detect": 3, "monitor": 3, "alert": 3, "anomaly": 3,
            "risk": 3, "pattern": 3, "threshold": 3,
            "analyze": 2, "investigate": 2, "diagnose": 2,
            "suspicious": 3, "unusual": 3, "outlier": 3,
            "deviation": 2, "variance": 2, "correlation": 2,
            "predict": 2, "forecast": 2, "trend": 1,
            "quality": 2, "compliance": 2, "audit": 2,
            "compare": 1, "benchmark": 1,
            "root cause": 3, "explain why": 2
        },
        "anti_keywords": {
            "report": -1, "dashboard": -1, "template": -2,
            "clone": -3, "industry": -2
        }
    },
    "domain": {
        "keywords": {
            "template": 4, "clone": 4, "industry": 3,
            "retail": 3, "fintech": 3, "healthcare": 3,
            "saas": 3, "manufacturing": 3, "logistics": 3,
            "banking": 3, "ecommerce": 3, "e-commerce": 3,
            "domain": 3, "organization": 2, "vertical": 2,
            "best practice": 2, "standard": 2, "benchmark": 1,
            "use case": 2, "prebuilt": 3, "predefined": 3
        },
        "anti_keywords": {
            "custom": -2, "from scratch": -3, "build new": -2
        }
    }
}

# Scoring weights for the validation scoring matrix
VALIDATION_WEIGHTS = {
    "intent_clarity": 0.30,
    "schema_relevance": 0.25,
    "domain_alignment": 0.20,
    "safety": 0.15,
    "feasibility": 0.10
}


class BuilderOrchestratorService:
    """
    Routes user instructions to the appropriate builder engine.

    Flow:
    1. User enters instruction
    2. If manual selection -> route directly
    3. Else -> hybrid auto-detect:
       a. Keyword scoring
       b. LLM classification (if ambiguous)
       c. Confidence scoring
       d. Clarification if needed
    """

    def __init__(self):
        self.scoring_patterns = SCORING_PATTERNS
        self.confidence_threshold_auto = 0.75
        self.confidence_threshold_clarify = 0.50

    async def classify_instruction(
        self,
        instruction: str,
        schema_metadata: Optional[Dict[str, Any]] = None,
        manual_selection: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Classify a user instruction and determine the target builder.

        Returns:
        {
            "intent_type": "report" | "analysis" | "domain",
            "confidence_score": 0.0-1.0,
            "clarification_required": bool,
            "missing_info": [],
            "risk_flags": [],
            "recommended_builder": str,
            "scoring_breakdown": {},
            "auto_proceed": bool
        }
        """
        # Manual selection bypasses auto-detect
        if manual_selection and manual_selection in ["report", "analysis", "domain"]:
            return {
                "intent_type": manual_selection,
                "confidence_score": 1.0,
                "clarification_required": False,
                "missing_info": [],
                "risk_flags": [],
                "recommended_builder": manual_selection,
                "scoring_breakdown": {"manual_selection": True},
                "auto_proceed": True
            }

        # Step 1: Keyword-based scoring
        keyword_scores = self._score_by_keywords(instruction)

        # Step 2: Determine if we need LLM classification
        max_score = max(keyword_scores.values()) if keyword_scores else 0
        score_gap = self._calculate_score_gap(keyword_scores)

        if max_score < 3 or score_gap < 2:
            # Ambiguous - use LLM classification
            llm_result = await self._llm_classify(instruction, schema_metadata)
            # Merge scores
            keyword_scores = self._merge_scores(keyword_scores, llm_result)

        # Step 3: Normalize to confidence scores
        result = self._compute_final_classification(instruction, keyword_scores, schema_metadata)

        logger.info(
            f"Classified instruction: type={result['intent_type']}, "
            f"confidence={result['confidence_score']:.2f}, "
            f"auto_proceed={result['auto_proceed']}"
        )

        return result

    def _score_by_keywords(self, instruction: str) -> Dict[str, float]:
        """Score instruction against keyword patterns for each builder."""
        instruction_lower = instruction.lower()
        scores = {}

        for builder_type, patterns in self.scoring_patterns.items():
            score = 0.0

            # Positive keywords
            for keyword, weight in patterns["keywords"].items():
                if keyword in instruction_lower:
                    score += weight

            # Anti-keywords (reduce score)
            for keyword, weight in patterns.get("anti_keywords", {}).items():
                if keyword in instruction_lower:
                    score += weight  # weight is negative

            scores[builder_type] = max(score, 0)

        return scores

    def _calculate_score_gap(self, scores: Dict[str, float]) -> float:
        """Calculate gap between top two scores."""
        sorted_scores = sorted(scores.values(), reverse=True)
        if len(sorted_scores) >= 2:
            return sorted_scores[0] - sorted_scores[1]
        return sorted_scores[0] if sorted_scores else 0

    async def _llm_classify(
        self,
        instruction: str,
        schema_metadata: Optional[Dict[str, Any]]
    ) -> Dict[str, float]:
        """Use LLM for classification when keyword scoring is ambiguous."""
        prompt = f"""
Classify this user instruction into one of three categories:
1. "report" - User wants to generate reports, dashboards, KPIs, summaries, aggregations
2. "analysis" - User wants anomaly detection, risk monitoring, pattern analysis, threshold alerts
3. "domain" - User wants to use an industry template, clone a predefined workflow, or leverage domain expertise

User Instruction: "{instruction}"

Provide JSON with confidence scores (0-1) for each:
{{
  "report": 0.0,
  "analysis": 0.0,
  "domain": 0.0,
  "reasoning": "brief explanation"
}}

Response (JSON only):
"""
        try:
            client = openai_client_service.client
            response = await client.chat.completions.create(
                model=settings.openai_model,
                messages=[
                    {"role": "system", "content": "You are an intent classification expert. Respond with JSON only."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=300
            )
            result = json.loads(response.choices[0].message.content)
            return {
                "report": result.get("report", 0) * 10,
                "analysis": result.get("analysis", 0) * 10,
                "domain": result.get("domain", 0) * 10
            }
        except Exception as e:
            logger.warning(f"LLM classification failed: {e}")
            return {"report": 0, "analysis": 0, "domain": 0}

    def _merge_scores(
        self,
        keyword_scores: Dict[str, float],
        llm_scores: Dict[str, float]
    ) -> Dict[str, float]:
        """Merge keyword and LLM scores with weighting."""
        merged = {}
        keyword_weight = 0.4
        llm_weight = 0.6

        for builder in ["report", "analysis", "domain"]:
            merged[builder] = (
                keyword_scores.get(builder, 0) * keyword_weight +
                llm_scores.get(builder, 0) * llm_weight
            )

        return merged

    def _compute_final_classification(
        self,
        instruction: str,
        scores: Dict[str, float],
        schema_metadata: Optional[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Compute final classification result with confidence and recommendations."""
        total = sum(scores.values())
        if total == 0:
            total = 1  # Avoid division by zero

        # Normalize to 0-1
        normalized = {k: v / total for k, v in scores.items()}

        # Find winner
        winner = max(normalized, key=normalized.get)
        confidence = normalized[winner]

        # Determine if clarification is needed
        auto_proceed = confidence >= self.confidence_threshold_auto
        clarification = self.confidence_threshold_clarify <= confidence < self.confidence_threshold_auto
        reject = confidence < self.confidence_threshold_clarify

        # Detect missing info
        missing_info = self._detect_missing_info(instruction, winner)

        # Detect risk flags
        risk_flags = self._detect_risk_flags(instruction)

        return {
            "intent_type": winner,
            "confidence_score": round(confidence, 3),
            "clarification_required": clarification or bool(missing_info),
            "missing_info": missing_info,
            "risk_flags": risk_flags,
            "recommended_builder": winner,
            "scoring_breakdown": {
                "raw_scores": {k: round(v, 2) for k, v in scores.items()},
                "normalized": {k: round(v, 3) for k, v in normalized.items()},
                "threshold_auto": self.confidence_threshold_auto,
                "threshold_clarify": self.confidence_threshold_clarify
            },
            "auto_proceed": auto_proceed and not reject
        }

    def _detect_missing_info(self, instruction: str, intent_type: str) -> List[str]:
        """Detect potentially missing information."""
        missing = []
        instruction_lower = instruction.lower()

        if intent_type == "report":
            if not any(word in instruction_lower for word in ["time", "date", "period", "month", "year", "week", "quarter"]):
                missing.append("Time period not specified")

        if intent_type == "analysis":
            if not any(word in instruction_lower for word in ["threshold", "limit", "above", "below", "more than", "less than"]):
                missing.append("No threshold or criteria specified")

        if intent_type == "domain":
            if not any(word in instruction_lower for word in list(SCORING_PATTERNS["domain"]["keywords"].keys())):
                missing.append("Specific domain or template not identified")

        return missing

    def _detect_risk_flags(self, instruction: str) -> List[str]:
        """Detect potential risk flags in the instruction."""
        flags = []
        instruction_lower = instruction.lower()

        dangerous_patterns = [
            ("delete", "Destructive operation requested"),
            ("drop", "Destructive operation requested"),
            ("truncate", "Destructive operation requested"),
            ("update ", "Write operation requested"),
            ("insert ", "Write operation requested"),
            ("all data", "Potentially broad data access"),
            ("everything", "Potentially broad data access"),
            ("password", "Sensitive data access"),
            ("secret", "Sensitive data access"),
            ("credential", "Sensitive data access"),
        ]

        for pattern, flag in dangerous_patterns:
            if pattern in instruction_lower:
                flags.append(flag)

        return list(set(flags))  # Deduplicate

    async def store_builder_routing_pattern(
        self,
        instruction: str,
        source_agent_type: str,
        target_agent_type: str,
        confidence_score: float,
        successful_adaptation: bool,
        metadata: Dict[str, Any] = None
    ):
        """
        Store successful builder routing patterns for cross-agent learning.
        
        Args:
            instruction: The user instruction
            source_agent_type: The initially detected agent type
            target_agent_type: The actual selected agent type
            confidence_score: The confidence in the routing decision
            successful_adaptation: Whether the routing led to successful outcome
            metadata: Additional metadata
        """
        try:
            # This method would be called from the API layer where we have DB access
            logger.debug(f"Builder routing pattern would be stored in MCP: {source_agent_type} -> {target_agent_type}")
        except Exception as e:
            logger.error(f"Failed to store builder routing pattern in MCP: {e}")

    async def get_cross_agent_patterns(
        self,
        source_agent_type: str,
        target_agent_type: str = None,
        limit: int = 5
    ) -> List[Dict[str, Any]]:
        """
        Retrieve cross-agent learning patterns for improved routing.
        
        Args:
            source_agent_type: The source agent type
            target_agent_type: The target agent type (optional)
            limit: Maximum number of patterns to return
        
        Returns:
            List of cross-agent patterns
        """
        try:
            # This method would be called from the API layer where we have DB access
            logger.debug(f"Retrieving cross-agent patterns for: {source_agent_type} -> {target_agent_type}")
            return []  # Placeholder
        except Exception as e:
            logger.error(f"Failed to retrieve cross-agent patterns from MCP: {e}")
            return []


# Global instance
builder_orchestrator_service = BuilderOrchestratorService()
