# -*- coding: utf-8 -*-
"""
调度器（Orchestrator）
控制实验流程：天数/轮次/脚本，注入 profile 与 task，记录日志
支持实时保存和断点续跑
"""

import os
import json
import random
from datetime import datetime, timedelta
from typing import List, Dict, Optional, Tuple, Set
from tqdm import tqdm

from models import (
    ParticipantProfile, Turn, DaySummary, SessionTranscript,
    BehaviorMetrics, CodingResult, Evidence
)
from agents import UserSimAgent, ChatAIAgent, CoderAgent
from population import PopulationGenerator, print_population_summary
import config


class Orchestrator:
    """实验调度器（支持实时保存与断点续跑）"""
    
    def __init__(self, exp_config: config.ExperimentConfig = None):
        """
        Args:
            exp_config: 实验配置
        """
        self.config = exp_config or config.ExperimentConfig()
        
        # 初始化智能体
        self.user_sim = UserSimAgent()
        self.chat_ai_b1 = ChatAIAgent(condition="B1")
        self.chat_ai_b2 = ChatAIAgent(condition="B2")
        self.coder = CoderAgent()
        
        # 数据存储
        self.all_turns: List[Turn] = []
        self.all_summaries: List[DaySummary] = []
        
        # 文件路径
        self.turns_path = os.path.join(self.config.output_dir, self.config.turns_file)
        self.summary_path = os.path.join(self.config.output_dir, self.config.daily_summary_file)
        self.progress_path = os.path.join(self.config.output_dir, "progress.json")
        self.profiles_path = os.path.join(self.config.output_dir, "profiles.json")
        
        # 已完成的会话记录（用于断点续跑）
        self.completed_sessions: Set[str] = set()
        self.completed_codings: Set[str] = set()
        
    def run_experiment(
        self, 
        n_participants: int = None,
        n_days: int = None,
        seed: int = None,
        resume: bool = True,
        expand: bool = False
    ):
        """
        运行完整实验
        
        Args:
            n_participants: 被试数量
            n_days: 实验天数
            seed: 随机种子
            resume: 是否继续之前未完成的实验
            expand: 是否在已有基础上扩展参与者数量
        """
        n_participants = n_participants or self.config.n_participants
        n_days = n_days or self.config.n_days
        seed = seed or self.config.current_seed
        
        print("\n" + "=" * 70)
        print("STARTING EXPERIMENT")
        print("=" * 70)
        print(f"Target Participants: {n_participants}")
        print(f"Days: {n_days}")
        print(f"Random Seed: {seed}")
        print(f"Resume Mode: {resume}")
        print(f"Expand Mode: {expand}")
        print("=" * 70 + "\n")
        
        # Step 1: 加载或生成人群
        print("[Step 1/4] Loading/Generating participant profiles...")
        profiles = self._load_or_generate_profiles(n_participants, seed, expand=expand)
        print_population_summary(profiles)
        
        # Step 2: 加载已有进度（如果是续跑模式）
        if resume or expand:
            self._load_progress()
            self._load_existing_data()
            print(f"  Loaded progress: {len(self.completed_sessions)} sessions, {len(self.completed_codings)} codings completed")
        
        # Step 3: 运行每日模拟
        print("[Step 2/4] Running daily simulations...")
        self._run_all_simulations(profiles, n_days)
        
        # Step 4: 保存最终进度
        print("\n[Step 3/4] Finalizing data...")
        self._save_progress(len(profiles), n_days, seed, completed=True)
        
        # Step 5: 提取特征
        print("[Step 4/4] Extracting features...")
        features_df = self._extract_features()
        
        print("\n" + "=" * 70)
        print("EXPERIMENT COMPLETED")
        print("=" * 70)
        print(f"Total Participants: {len(profiles)}")
        print(f"Turns saved to: {self.turns_path}")
        print(f"Summaries saved to: {self.summary_path}")
        print(f"Features saved to: {os.path.join(self.config.output_dir, self.config.features_file)}")
        print("=" * 70 + "\n")
        
        return features_df
    
    def _load_or_generate_profiles(
        self, 
        n_participants: int, 
        seed: int,
        expand: bool = False
    ) -> List[ParticipantProfile]:
        """加载已有 profiles 或生成新的，支持扩展"""
        existing_profiles = []
        
        if os.path.exists(self.profiles_path):
            print("  Loading existing profiles...")
            with open(self.profiles_path, 'r', encoding='utf-8') as f:
                profiles_data = json.load(f)
            
            for p in profiles_data:
                existing_profiles.append(ParticipantProfile(**p))
            
            print(f"  Loaded {len(existing_profiles)} existing profiles")
            
            # 如果不是扩展模式，或者已有数量足够，直接返回
            if not expand or len(existing_profiles) >= n_participants:
                return existing_profiles
            
            # 扩展模式：需要添加更多参与者
            n_to_add = n_participants - len(existing_profiles)
            print(f"  Expanding: need to add {n_to_add} more participants...")
            
            # 生成新 profiles（从已有数量的下一个ID开始）
            generator = PopulationGenerator(seed=seed + len(existing_profiles))
            new_profiles = generator.generate_population(
                n_total=n_to_add,
                start_id=len(existing_profiles) + 1
            )
            
            # 合并
            all_profiles = existing_profiles + new_profiles
            
            # 保存更新后的 profiles
            profiles_data = [p.to_dict() for p in all_profiles]
            with open(self.profiles_path, 'w', encoding='utf-8') as f:
                json.dump(profiles_data, f, ensure_ascii=False, indent=2)
            
            print(f"  Total profiles after expansion: {len(all_profiles)}")
            return all_profiles
        
        # 没有已存在的，生成新 profiles
        print("  Generating new profiles...")
        generator = PopulationGenerator(seed=seed)
        profiles = generator.generate_population(n_total=n_participants)
        
        # 保存 profiles
        profiles_data = [p.to_dict() for p in profiles]
        with open(self.profiles_path, 'w', encoding='utf-8') as f:
            json.dump(profiles_data, f, ensure_ascii=False, indent=2)
        
        print(f"  Saved {len(profiles)} profiles to {self.profiles_path}")
        return profiles
    
    def _load_progress(self):
        """加载进度文件"""
        if os.path.exists(self.progress_path):
            with open(self.progress_path, 'r', encoding='utf-8') as f:
                progress = json.load(f)
            
            self.completed_sessions = set(progress.get("completed_sessions", []))
            self.completed_codings = set(progress.get("completed_codings", []))
            print(f"  Progress file loaded")
    
    def _load_existing_data(self):
        """加载已有的 turns 和 summaries"""
        # 加载 turns
        if os.path.exists(self.turns_path):
            with open(self.turns_path, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        data = json.loads(line)
                        turn = Turn(
                            participant_id=data["participant_id"],
                            condition=data["condition"],
                            group=data["group"],
                            day=data["day"],
                            session=data["session"],
                            session_id=data["session_id"],
                            turn_id=data["turn_id"],
                            speaker=data["speaker"],
                            timestamp=data["timestamp"],
                            text=data["text"]
                        )
                        self.all_turns.append(turn)
            print(f"  Loaded {len(self.all_turns)} turns from file")
        
        # 加载 summaries
        if os.path.exists(self.summary_path):
            with open(self.summary_path, 'r', encoding='utf-8') as f:
                for line in f:
                    if line.strip():
                        data = json.loads(line)
                        behavior = BehaviorMetrics(**data["behavior"])
                        
                        # 解析 coding result
                        coding_data = data["llm_coding"]
                        coding_result = CodingResult()
                        coding_result.scores = coding_data.get("scores", {})
                        coding_result.rationales = coding_data.get("rationales", {})
                        
                        for dim, evidences in coding_data.get("evidence", {}).items():
                            coding_result.evidence[dim] = [
                                Evidence(turn=e["turn"], quote=e["quote"]) 
                                for e in evidences
                            ]
                        
                        summary = DaySummary(
                            participant_id=data["participant_id"],
                            condition=data["condition"],
                            group=data["group"],
                            day=data["day"],
                            behavior=behavior,
                            llm_coding=coding_result
                        )
                        self.all_summaries.append(summary)
            print(f"  Loaded {len(self.all_summaries)} summaries from file")
    
    def _save_progress(
        self, 
        n_participants: int, 
        n_days: int, 
        seed: int,
        completed: bool = False
    ):
        """保存进度文件"""
        progress = {
            "n_participants": n_participants,
            "n_days": n_days,
            "seed": seed,
            "completed_sessions": list(self.completed_sessions),
            "completed_codings": list(self.completed_codings),
            "last_update": datetime.now().isoformat(),
            "experiment_completed": completed,
        }
        
        with open(self.progress_path, 'w', encoding='utf-8') as f:
            json.dump(progress, f, ensure_ascii=False, indent=2)
    
    def _append_turn(self, turn: Turn):
        """追加保存单个 turn"""
        self.all_turns.append(turn)
        
        # 实时追加到文件
        with open(self.turns_path, 'a', encoding='utf-8') as f:
            f.write(turn.to_json() + '\n')
    
    def _append_summary(self, summary: DaySummary):
        """追加保存单个 summary"""
        self.all_summaries.append(summary)
        
        # 实时追加到文件
        with open(self.summary_path, 'a', encoding='utf-8') as f:
            f.write(summary.to_json() + '\n')
    
    def _get_session_key(self, participant_id: str, day: int, session: str) -> str:
        """生成会话唯一标识"""
        return f"{participant_id}_D{day}_{session}"
    
    def _get_coding_key(self, participant_id: str, day: int) -> str:
        """生成编码唯一标识"""
        return f"{participant_id}_D{day}_coding"
    
    def _run_all_simulations(
        self, 
        profiles: List[ParticipantProfile], 
        n_days: int
    ):
        """运行所有被试的模拟"""
        total_sessions = len(profiles) * n_days * 2  # 每天2个session
        
        # 计算已完成的数量
        completed_count = len(self.completed_sessions)
        
        with tqdm(total=total_sessions, initial=completed_count, 
                  desc="Simulating conversations") as pbar:
            for profile in profiles:
                for day in range(1, n_days + 1):
                    # Morning check-in
                    session_key = self._get_session_key(
                        profile.participant_id, day, "morning_checkin"
                    )
                    if session_key not in self.completed_sessions:
                        self._run_session(profile, day, "morning_checkin")
                        self.completed_sessions.add(session_key)
                        self._save_progress(len(profiles), n_days, 
                                          self.config.current_seed)
                    pbar.update(1)
                    
                    # Night diary
                    session_key = self._get_session_key(
                        profile.participant_id, day, "night_diary"
                    )
                    if session_key not in self.completed_sessions:
                        self._run_session(profile, day, "night_diary")
                        self.completed_sessions.add(session_key)
                        self._save_progress(len(profiles), n_days,
                                          self.config.current_seed)
                    pbar.update(1)
                    
                    # 编码当天对话
                    coding_key = self._get_coding_key(profile.participant_id, day)
                    if coding_key not in self.completed_codings:
                        self._code_day(profile, day)
                        self.completed_codings.add(coding_key)
                        self._save_progress(len(profiles), n_days,
                                          self.config.current_seed)
    
    def _run_session(
        self, 
        profile: ParticipantProfile, 
        day: int, 
        session: str
    ):
        """运行单个会话"""
        # 获取 ChatAI
        chat_ai = self.chat_ai_b1 if profile.condition == "B1" else self.chat_ai_b2
        
        # 确定对话轮次
        if session == "morning_checkin":
            n_rounds = random.randint(*self.config.morning_rounds)
        else:
            n_rounds = random.randint(*self.config.night_rounds)
        
        # 获取任务提示
        theme = config.DAILY_THEMES.get(day, config.DAILY_THEMES[1])
        task_prompt = theme["morning_prompt"] if "morning" in session else theme["night_prompt"]
        
        # 对话历史
        conversation_history = []
        session_id = f"{profile.participant_id}_{profile.condition}_D{day}_{session[0].upper()}"
        
        # 基础时间戳
        base_time = datetime(2026, 1, 24, 8 if "morning" in session else 21, 0, 0)
        base_time += timedelta(days=day-1)
        
        for round_idx in range(n_rounds):
            turn_id = round_idx * 2 + 1
            timestamp = base_time + timedelta(minutes=round_idx * 3)
            
            # User 发言
            if round_idx == 0:
                user_text = self.user_sim.generate_initial_message(
                    profile_text=profile.get_profile_injection_text(),
                    task_prompt=task_prompt,
                    day=day,
                    session=session
                )
            else:
                user_text = self.user_sim.generate_response(
                    profile_text=profile.get_profile_injection_text(),
                    task_prompt=task_prompt,
                    conversation_history=conversation_history,
                    day=day,
                    session=session
                )
            
            if not user_text:
                user_text = "I'm not sure what to say right now."
            
            # 记录用户发言（实时保存）
            user_turn = Turn(
                participant_id=profile.participant_id,
                condition=profile.condition,
                group=profile.group,
                day=day,
                session=session,
                session_id=session_id,
                turn_id=turn_id,
                speaker="user",
                timestamp=timestamp.isoformat(),
                text=user_text
            )
            self._append_turn(user_turn)  # 实时保存
            conversation_history.append({"role": "user", "content": user_text})
            
            # AI 回复
            ai_text = chat_ai.generate_response(
                user_message=user_text,
                conversation_history=conversation_history[:-1] if len(conversation_history) > 1 else None
            )
            
            if not ai_text:
                ai_text = "I understand. Is there anything specific you'd like to talk about?"
            
            # 记录 AI 发言（实时保存）
            ai_turn = Turn(
                participant_id=profile.participant_id,
                condition=profile.condition,
                group=profile.group,
                day=day,
                session=session,
                session_id=session_id,
                turn_id=turn_id + 1,
                speaker="assistant",
                timestamp=(timestamp + timedelta(seconds=30)).isoformat(),
                text=ai_text
            )
            self._append_turn(ai_turn)  # 实时保存
            conversation_history.append({"role": "assistant", "content": ai_text})
    
    def _code_day(self, profile: ParticipantProfile, day: int):
        """对当天对话进行编码"""
        # 获取当天所有轮次
        day_turns = [
            t for t in self.all_turns 
            if t.participant_id == profile.participant_id and t.day == day
        ]
        
        if not day_turns:
            return
        
        # 构建 transcript
        transcript = SessionTranscript(
            participant_id=profile.participant_id,
            condition=profile.condition,
            group=profile.group,
            day=day,
            session="full_day",
            turns=day_turns
        )
        
        # 计算行为指标
        behavior = self._compute_behavior_metrics(day_turns)
        
        # LLM 编码
        coding_result = self.coder.code_transcript(
            transcript=transcript.get_transcript_text(),
            participant_id=profile.participant_id,
            day=day
        )
        
        # 创建日摘要（实时保存）
        summary = DaySummary(
            participant_id=profile.participant_id,
            condition=profile.condition,
            group=profile.group,
            day=day,
            behavior=behavior,
            llm_coding=coding_result
        )
        
        self._append_summary(summary)  # 实时保存
    
    def _compute_behavior_metrics(self, turns: List[Turn]) -> BehaviorMetrics:
        """计算行为指标"""
        user_turns = [t for t in turns if t.speaker == "user"]
        ai_turns = [t for t in turns if t.speaker == "assistant"]
        
        metrics = BehaviorMetrics(
            num_user_messages=len(user_turns),
            num_ai_messages=len(ai_turns),
            total_user_chars=sum(t.n_chars for t in user_turns),
            total_ai_chars=sum(t.n_chars for t in ai_turns),
        )
        
        if user_turns:
            metrics.avg_user_msg_len = metrics.total_user_chars / len(user_turns)
        if ai_turns:
            metrics.avg_ai_msg_len = metrics.total_ai_chars / len(ai_turns)
        
        # 检查是否有夜间回访（简化逻辑）
        night_turns = [t for t in user_turns if "night" in t.session]
        if len(night_turns) > 4:
            metrics.revisit_initiation = True
        
        return metrics
    
    def _extract_features(self):
        """提取特征到 CSV"""
        import pandas as pd
        
        records = []
        for summary in self.all_summaries:
            record = {
                "participant_id": summary.participant_id,
                "condition": summary.condition,
                "group": summary.group,
                "day": summary.day,
                # 行为指标
                "num_user_messages": summary.behavior.num_user_messages,
                "num_ai_messages": summary.behavior.num_ai_messages,
                "total_user_chars": summary.behavior.total_user_chars,
                "total_ai_chars": summary.behavior.total_ai_chars,
                "avg_user_msg_len": summary.behavior.avg_user_msg_len,
                "avg_ai_msg_len": summary.behavior.avg_ai_msg_len,
                "revisit_initiation": int(summary.behavior.revisit_initiation),
            }
            
            # 编码分数
            for dim in config.CODING_DIMENSIONS:
                record[dim] = summary.llm_coding.scores.get(dim, 4)
            
            records.append(record)
        
        df = pd.DataFrame(records)
        df.to_csv(
            os.path.join(self.config.output_dir, self.config.features_file),
            index=False,
            encoding='utf-8-sig'
        )
        
        return df


def run_mini_experiment(n_participants: int = 4, n_days: int = 2, resume: bool = True, expand: bool = False):
    """运行小规模测试实验"""
    exp_config = config.ExperimentConfig(
        n_participants=n_participants,
        n_days=n_days,
    )
    
    orchestrator = Orchestrator(exp_config)
    return orchestrator.run_experiment(
        n_participants=n_participants,
        n_days=n_days,
        seed=42,
        resume=resume,
        expand=expand
    )


if __name__ == "__main__":
    # 测试运行
    run_mini_experiment(n_participants=4, n_days=2, resume=True)
