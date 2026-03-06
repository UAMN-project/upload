# -*- coding: utf-8 -*-
"""
数据模型定义
包含 Profile、Turn、DaySummary 等数据结构
"""

from dataclasses import dataclass, field
from typing import List, Dict, Any, Optional
from datetime import datetime
import json


@dataclass
class ParticipantProfile:
    """被试档案"""
    participant_id: str
    group: str  # G1-G4
    condition: str  # B1 or B2
    
    # 心理特征参数 (1-7)
    loneliness_baseline: float
    social_support: float
    attachment_anxiety: float
    attachment_avoidance: float
    identity_clarity: float
    self_disclosure_tendency: float
    ai_literacy: float
    need_for_affiliation: float
    stress_level: float
    
    # 元数据
    random_seed: int = 42
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "participant_id": self.participant_id,
            "group": self.group,
            "condition": self.condition,
            "loneliness_baseline": self.loneliness_baseline,
            "social_support": self.social_support,
            "attachment_anxiety": self.attachment_anxiety,
            "attachment_avoidance": self.attachment_avoidance,
            "identity_clarity": self.identity_clarity,
            "self_disclosure_tendency": self.self_disclosure_tendency,
            "ai_literacy": self.ai_literacy,
            "need_for_affiliation": self.need_for_affiliation,
            "stress_level": self.stress_level,
            "random_seed": self.random_seed,
        }
    
    def get_profile_injection_text(self) -> str:
        """生成注入到 UserSim 的 profile 文本"""
        return f"""Your psychological profile:
- Loneliness baseline: {self.loneliness_baseline}/7 (higher = more lonely)
- Social support: {self.social_support}/7 (higher = more support)
- Attachment anxiety: {self.attachment_anxiety}/7 (higher = more anxious about relationships)
- Attachment avoidance: {self.attachment_avoidance}/7 (higher = more avoidant)
- Identity clarity: {self.identity_clarity}/7 (higher = clearer sense of self)
- Self-disclosure tendency: {self.self_disclosure_tendency}/7 (higher = more willing to share)
- AI literacy: {self.ai_literacy}/7 (higher = more tech-savvy)
- Need for affiliation: {self.need_for_affiliation}/7 (higher = more need for connection)
- Stress level: {self.stress_level}/7 (higher = more stressed)

Behave consistently with this profile. If you have high loneliness, you may express more longing for connection.
If you have high attachment anxiety, you may seek more reassurance. Stay in character throughout."""


@dataclass
class Turn:
    """单轮对话"""
    participant_id: str
    condition: str
    group: str
    day: int
    session: str  # "morning_checkin" or "night_diary"
    session_id: str
    turn_id: int
    speaker: str  # "user" or "assistant"
    timestamp: str
    text: str
    n_chars: int = 0
    
    def __post_init__(self):
        self.n_chars = len(self.text)
        if not self.session_id:
            self.session_id = f"{self.participant_id}_{self.condition}_D{self.day}_{self.session[0].upper()}"
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "participant_id": self.participant_id,
            "condition": self.condition,
            "group": self.group,
            "day": self.day,
            "session": self.session,
            "session_id": self.session_id,
            "turn_id": self.turn_id,
            "speaker": self.speaker,
            "timestamp": self.timestamp,
            "text": self.text,
            "n_chars": self.n_chars,
        }
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False)


@dataclass
class Evidence:
    """编码证据"""
    turn: int
    quote: str
    
    def to_dict(self) -> Dict[str, Any]:
        return {"turn": self.turn, "quote": self.quote}


@dataclass
class CodingResult:
    """编码结果"""
    scores: Dict[str, float] = field(default_factory=dict)
    evidence: Dict[str, List[Evidence]] = field(default_factory=dict)
    rationales: Dict[str, str] = field(default_factory=dict)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "scores": self.scores,
            "evidence": {k: [e.to_dict() for e in v] for k, v in self.evidence.items()},
            "rationales": self.rationales,
        }


@dataclass
class BehaviorMetrics:
    """行为指标"""
    num_user_messages: int = 0
    num_ai_messages: int = 0
    total_user_chars: int = 0
    total_ai_chars: int = 0
    avg_user_msg_len: float = 0.0
    avg_ai_msg_len: float = 0.0
    revisit_initiation: bool = False
    night_first_latency_sec: float = 0.0
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "num_user_messages": self.num_user_messages,
            "num_ai_messages": self.num_ai_messages,
            "total_user_chars": self.total_user_chars,
            "total_ai_chars": self.total_ai_chars,
            "avg_user_msg_len": self.avg_user_msg_len,
            "avg_ai_msg_len": self.avg_ai_msg_len,
            "revisit_initiation": self.revisit_initiation,
            "night_first_latency_sec": self.night_first_latency_sec,
        }


@dataclass
class DaySummary:
    """每日摘要"""
    participant_id: str
    condition: str
    group: str
    day: int
    behavior: BehaviorMetrics = field(default_factory=BehaviorMetrics)
    llm_coding: CodingResult = field(default_factory=CodingResult)
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            "participant_id": self.participant_id,
            "condition": self.condition,
            "group": self.group,
            "day": self.day,
            "behavior": self.behavior.to_dict(),
            "llm_coding": self.llm_coding.to_dict(),
        }
    
    def to_json(self) -> str:
        return json.dumps(self.to_dict(), ensure_ascii=False)


@dataclass 
class SessionTranscript:
    """会话记录"""
    participant_id: str
    condition: str
    group: str
    day: int
    session: str
    turns: List[Turn] = field(default_factory=list)
    
    def get_transcript_text(self) -> str:
        """获取用于编码的对话文本"""
        lines = []
        for turn in self.turns:
            role = "USER" if turn.speaker == "user" else "AI"
            lines.append(f"[Turn {turn.turn_id}] {role}: {turn.text}")
        return "\n\n".join(lines)
    
    def get_user_turns_only(self) -> str:
        """仅获取用户发言"""
        lines = []
        for turn in self.turns:
            if turn.speaker == "user":
                lines.append(f"[Turn {turn.turn_id}] {turn.text}")
        return "\n\n".join(lines)

