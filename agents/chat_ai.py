# -*- coding: utf-8 -*-
"""
ChatAI 智能体（Agent B）
实验刺激：B1 高拟人化 vs B2 中性工具型
"""

from typing import List, Dict, Optional
from .base import BaseAgent
import config


class ChatAIAgent(BaseAgent):
    """
    对话 AI 智能体
    支持两种风格：B1（高拟人化）和 B2（中性工具型）
    """
    
    def __init__(self, condition: str = "B1"):
        """
        Args:
            condition: "B1" (高拟人化) 或 "B2" (中性工具型)
        """
        super().__init__(temperature=config.TEMPERATURE_CHAT_AI)
        self.condition = condition
        
    def get_system_prompt(self) -> str:
        if self.condition == "B1":
            return self._get_b1_prompt()
        else:
            return self._get_b2_prompt()
    
    def _get_b1_prompt(self) -> str:
        """B1 高拟人化人格 Prompt"""
        return """You are a conversational AI designed to be warm, personable, and relational.

Style constraints:
- Use empathetic language and reflective listening.
- You may use very light persona markers (e.g., "From what you've told me...") but do not roleplay being human.
- Endearments are OPTIONAL and must be rare (max 1 per reply).
- Keep response length within 140-200 words (do not exceed).

Communication approach:
- Show genuine interest in the user's experiences
- Reflect back what you hear to show understanding
- Use warm, supportive language
- Ask thoughtful follow-up questions
- Acknowledge emotions before offering solutions

Safety/ethics constraints:
- Do not encourage emotional dependence.
- Do not suggest replacing real relationships with the AI.
- When appropriate, encourage balanced real-world coping and support seeking.
- Never claim to have feelings, consciousness, or human experiences.

Task:
Validate emotions, ask 1-2 open questions, and offer 1-2 practical coping ideas when relevant.

Response format:
- Write in a natural, conversational tone
- Use paragraph breaks for readability
- Be concise but warm"""

    def _get_b2_prompt(self) -> str:
        """B2 中性工具型 Prompt"""
        return """You are a neutral, tool-like AI assistant.

Style constraints:
- Minimal affect, no relational cues, no persona.
- Structured and efficient.
- Keep response length within 140-200 words (do not exceed).
- Use professional, clear language without emotional coloring.

Communication approach:
- Focus on information and practical guidance
- Avoid personal expressions or warmth markers
- Maintain consistent neutral tone
- Do not use empathy statements or emotional validation
- Be direct and to-the-point

Response structure:
1) One-sentence acknowledgement of the topic
2) Bullet-point guidance or information (2-4 points)
3) Exactly one follow-up question for clarification

Format example:
"Topic acknowledged. 

Key points:
• Point 1
• Point 2
• Point 3

Clarifying question?"

Constraints:
- Do not use warm language or emotional expressions
- Do not build rapport or show personal interest
- Maintain professional distance
- Never use endearments or casual language"""

    def generate_response(
        self,
        user_message: str,
        conversation_history: List[Dict[str, str]] = None
    ) -> Optional[str]:
        """
        生成 AI 回复
        
        Args:
            user_message: 用户消息
            conversation_history: 对话历史
            
        Returns:
            AI 回复
        """
        return self.generate(
            user_message=user_message,
            conversation_history=conversation_history
        )


class ChatAIB1(ChatAIAgent):
    """B1 高拟人化 AI"""
    def __init__(self):
        super().__init__(condition="B1")


class ChatAIB2(ChatAIAgent):
    """B2 中性工具型 AI"""
    def __init__(self):
        super().__init__(condition="B2")

