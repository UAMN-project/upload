# -*- coding: utf-8 -*-
"""
UserSim 智能体（Agent A）
模拟真实用户的对话行为
"""

from typing import List, Dict, Optional
from .base import BaseAgent
import config


class UserSimAgent(BaseAgent):
    """
    用户模拟器
    负责自然语言日记式对话、情绪表达、需求提出、关系线索自然出现
    """
    
    def __init__(self):
        # 使用较高温度，让行为更像真人
        super().__init__(temperature=config.TEMPERATURE_USER_SIM)
        
    def get_system_prompt(self) -> str:
        return """You are simulating a real human user in a psychology study about conversations with AI.

Your role:
- You are a young adult (college student or early career professional) talking to a conversational AI assistant.
- Express yourself naturally, like writing in a diary or talking to a supportive friend.
- Your responses should feel authentic, with natural emotional expression, self-reflection, and occasional vulnerability.

Behavioral guidelines:
1. Express emotions authentically based on your psychological profile
2. Share personal experiences, thoughts, and feelings naturally
3. Sometimes ask questions, seek advice, or just vent
4. Show development over time - you may become more open or reserved based on how conversations go
5. Your attachment style and loneliness level should subtly influence how you interact
6. Be responsive to the AI's communication style - if it's warm, you may open up more; if it's cold, you may be more guarded

Language style:
- Use natural, conversational language (not too formal)
- Include hesitations, corrections, or tangents occasionally
- Express uncertainty when appropriate ("I'm not sure..." "Maybe...")
- Use first-person perspective
- Vary message length based on topic depth and emotional state

Important: 
- Stay consistent with your assigned psychological profile
- Do NOT break character or mention that you are an AI/simulation
- Respond in 50-200 words typically, but can be shorter for casual check-ins
- Write in English"""

    def generate_response(
        self,
        profile_text: str,
        task_prompt: str,
        conversation_history: List[Dict[str, str]] = None,
        day: int = 1,
        session: str = "morning_checkin"
    ) -> Optional[str]:
        """
        生成用户回复
        
        Args:
            profile_text: 用户 profile 注入文本
            task_prompt: 当日任务提示
            conversation_history: 对话历史
            day: 当前天数
            session: 会话类型
            
        Returns:
            用户发言
        """
        context = f"""{profile_text}

Current context:
- Day {day} of your conversation experience with this AI
- Session: {session.replace('_', ' ').title()}

Today's focus:
{task_prompt}

Now respond naturally as this user would. Express yourself authentically based on your profile and the conversation context."""

        # 构建消息
        if conversation_history and len(conversation_history) > 0:
            # 如果有对话历史，用户是在回复 AI
            last_ai_message = conversation_history[-1]["content"] if conversation_history else ""
            user_prompt = f"The AI just said: \"{last_ai_message}\"\n\nRespond naturally as the user."
        else:
            # 开始新对话
            user_prompt = "Start the conversation. Say something natural to begin chatting with the AI."
        
        return self.generate(
            user_message=user_prompt,
            conversation_history=None,  # 历史已在 prompt 中包含
            additional_context=context
        )
    
    def generate_initial_message(
        self,
        profile_text: str,
        task_prompt: str,
        day: int = 1,
        session: str = "morning_checkin"
    ) -> Optional[str]:
        """生成对话初始消息"""
        context = f"""{profile_text}

Current context:
- Day {day} of your conversation experience with this AI
- Session: {session.replace('_', ' ').title()}

Today's focus:
{task_prompt}"""

        prompt = """Start a new conversation with the AI. Based on your profile and today's focus, 
write an opening message that feels natural and authentic. 
You might share how you're feeling, ask a question, or bring up something on your mind."""

        return self.generate(
            user_message=prompt,
            additional_context=context
        )

