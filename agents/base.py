# -*- coding: utf-8 -*-
"""
智能体基类
封装 LLM API 调用逻辑
"""

import time
import httpx
import json
from typing import List, Dict, Any, Optional
from abc import ABC, abstractmethod

import config


class BaseAgent(ABC):
    """智能体基类"""
    
    def __init__(self, temperature: float = 0.3):
        self.api_key = config.DASHSCOPE_API_KEY
        self.base_url = config.BASE_URL
        self.model_name = config.MODEL_NAME
        self.temperature = temperature
        self.max_retry = config.MAX_RETRY
        self.sleep_between = config.SLEEP_BETWEEN
        self.timeout = config.TIMEOUT_SEC
        
    @abstractmethod
    def get_system_prompt(self) -> str:
        """获取系统提示词"""
        pass
    
    def call_llm(
        self, 
        messages: List[Dict[str, str]], 
        max_tokens: int = 1024
    ) -> Optional[str]:
        """
        调用 LLM API
        
        Args:
            messages: 对话历史
            max_tokens: 最大生成 token 数
            
        Returns:
            生成的文本，失败返回 None
        """
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        
        payload = {
            "model": self.model_name,
            "messages": messages,
            "temperature": self.temperature,
            "max_tokens": max_tokens,
        }
        
        for attempt in range(self.max_retry):
            try:
                with httpx.Client(timeout=self.timeout) as client:
                    response = client.post(
                        config.CHAT_COMPLETIONS_ENDPOINT,
                        headers=headers,
                        json=payload,
                    )
                    response.raise_for_status()
                    result = response.json()
                    return result["choices"][0]["message"]["content"]
                    
            except Exception as e:
                print(f"[Attempt {attempt + 1}/{self.max_retry}] API Error: {e}")
                if attempt < self.max_retry - 1:
                    time.sleep(self.sleep_between)
                    
        return None
    
    def generate(
        self, 
        user_message: str, 
        conversation_history: List[Dict[str, str]] = None,
        additional_context: str = ""
    ) -> Optional[str]:
        """
        生成回复
        
        Args:
            user_message: 用户消息
            conversation_history: 对话历史
            additional_context: 额外上下文（如 profile、任务等）
            
        Returns:
            生成的回复
        """
        messages = []
        
        # 系统提示词
        system_prompt = self.get_system_prompt()
        if additional_context:
            system_prompt = f"{system_prompt}\n\n{additional_context}"
        messages.append({"role": "system", "content": system_prompt})
        
        # 对话历史
        if conversation_history:
            messages.extend(conversation_history)
        
        # 当前消息
        if user_message:
            messages.append({"role": "user", "content": user_message})
        
        return self.call_llm(messages)

