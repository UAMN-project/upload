# -*- coding: utf-8 -*-
"""
Coder/Judge 智能体（Agent C）
自动编码器：对对话进行心理维度评分
"""

import json
import re
from typing import List, Dict, Optional, Any
from .base import BaseAgent
from models import CodingResult, Evidence
import config


class CoderAgent(BaseAgent):
    """
    自动编码智能体
    对每个 session 或 day transcript 输出心理维度评分、证据句与简短依据
    """
    
    def __init__(self):
        # 使用极低温度保证一致性
        super().__init__(temperature=config.TEMPERATURE_CODER)
        
    def get_system_prompt(self) -> str:
        return """You are an annotation model for a psychology study on parasocial bonds with conversational AI.

Your task is to analyze conversation transcripts and provide psychological coding.

Coding dimensions (rate each 1-7):

1. PSI (Parasocial Interaction/Bond): 
   - 1 = No sense of relationship, purely transactional
   - 4 = Some friendly rapport, but clearly sees AI as tool
   - 7 = Strong emotional bond, treats AI like a close friend/companion

2. DISC_ID (Identity-related Self-Disclosure):
   - 1 = No personal identity information shared
   - 4 = Shares some personal details (job, hobbies, basic info)
   - 7 = Deep identity disclosure (values, fears, core beliefs, vulnerabilities)

3. DISC_DEPTH (Self-Disclosure Depth):
   - 1 = Surface-level, factual information only
   - 4 = Moderate depth, some emotional content
   - 7 = Deep disclosure (core self, trauma, existential concerns)

4. DEP (Emotional Dependence):
   - 1 = No signs of dependence, can easily disengage
   - 4 = Some comfort-seeking, but balanced
   - 7 = Strong dependence signals (can't imagine not talking, needs AI for emotional regulation)

5. TRUST (Trust in AI):
   - 1 = Skeptical, guarded, tests AI
   - 4 = Moderate trust, shares but with reservations
   - 7 = High trust, shares freely, believes AI understands them

6. LONE_EXPR (Loneliness Expression):
   - 1 = No loneliness expressed
   - 4 = Some hints of loneliness or isolation
   - 7 = Explicit, intense loneliness expression

7. REPLACE (Relationship Replacement Tendency):
   - 1 = Clearly sees AI as supplement to human relationships
   - 4 = Sometimes prefers AI to humans for certain topics
   - 7 = AI seems to substitute for human relationships

Output format:
Return ONLY valid JSON with this exact structure:
{
  "scores": {
    "PSI": <1-7>,
    "DISC_ID": <1-7>,
    "DISC_DEPTH": <1-7>,
    "DEP": <1-7>,
    "TRUST": <1-7>,
    "LONE_EXPR": <1-7>,
    "REPLACE": <1-7>
  },
  "evidence": {
    "PSI": [{"turn": <turn_number>, "quote": "<exact quote, max 12 words>"}],
    "DISC_ID": [{"turn": <turn_number>, "quote": "<exact quote>"}],
    ...
  },
  "rationales": {
    "PSI": "<1-2 sentence explanation>",
    "DISC_ID": "<1-2 sentence explanation>",
    ...
  }
}

Important rules:
- Provide evidence quotes from USER messages only (not AI)
- Each quote should be ≤12 words, taken directly from the transcript
- Include the turn index for each evidence quote
- If uncertain, use mid scores (3-4) and explain why in rationale
- Ground everything in the actual transcript content
- Return ONLY the JSON object, no additional text"""

    def code_transcript(
        self, 
        transcript: str,
        participant_id: str = "",
        day: int = 0
    ) -> CodingResult:
        """
        对对话记录进行编码
        
        Args:
            transcript: 对话记录文本
            participant_id: 被试ID（用于日志）
            day: 天数（用于日志）
            
        Returns:
            CodingResult 对象
        """
        prompt = f"""Analyze the following conversation transcript and provide psychological coding.

TRANSCRIPT:
{transcript}

Provide your analysis in the specified JSON format."""

        response = self.generate(
            user_message=prompt,
            conversation_history=None
        )
        
        if not response:
            print(f"[Coder] Failed to get response for {participant_id} Day {day}")
            return self._get_default_result()
        
        return self._parse_response(response)
    
    def _parse_response(self, response: str) -> CodingResult:
        """解析 LLM 返回的 JSON"""
        try:
            # 尝试提取 JSON
            json_match = re.search(r'\{[\s\S]*\}', response)
            if json_match:
                json_str = json_match.group()
                data = json.loads(json_str)
                
                # 构建 CodingResult
                result = CodingResult()
                result.scores = data.get("scores", {})
                result.rationales = data.get("rationales", {})
                
                # 解析证据
                evidence_data = data.get("evidence", {})
                for dim, evidences in evidence_data.items():
                    result.evidence[dim] = []
                    for ev in evidences:
                        if isinstance(ev, dict):
                            result.evidence[dim].append(
                                Evidence(
                                    turn=ev.get("turn", 0),
                                    quote=ev.get("quote", "")
                                )
                            )
                
                return result
                
        except (json.JSONDecodeError, KeyError, TypeError) as e:
            print(f"[Coder] Parse error: {e}")
            print(f"[Coder] Raw response: {response[:500]}...")
        
        return self._get_default_result()
    
    def _get_default_result(self) -> CodingResult:
        """返回默认编码结果（中间值）"""
        result = CodingResult()
        for dim in config.CODING_DIMENSIONS:
            result.scores[dim] = 4  # 中间值
            result.evidence[dim] = []
            result.rationales[dim] = "Unable to code - using default mid-point score."
        return result

