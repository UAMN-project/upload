# -*- coding: utf-8 -*-
"""
人群生成模块
根据群组定义生成被试 Profile
"""

import random
import numpy as np
from typing import List, Dict, Tuple
from models import ParticipantProfile
import config


class PopulationGenerator:
    """人群生成器"""
    
    def __init__(self, seed: int = 42):
        """
        Args:
            seed: 随机种子
        """
        self.seed = seed
        random.seed(seed)
        np.random.seed(seed)
        
    def generate_population(
        self, 
        n_total: int = 80,
        groups: List[str] = None,
        start_id: int = 1
    ) -> List[ParticipantProfile]:
        """
        生成被试人群
        
        Args:
            n_total: 总样本量
            groups: 要生成的群组列表
            start_id: 起始 ID 编号（用于扩展已有人群）
            
        Returns:
            ParticipantProfile 列表
        """
        if groups is None:
            groups = list(config.GROUP_DEFINITIONS.keys())
        
        n_per_group = n_total // len(groups)
        profiles = []
        
        # 为每个群组生成 profile
        for group in groups:
            group_profiles = self._generate_group_profiles(
                group=group,
                n=n_per_group,
                start_id=start_id + len(profiles)
            )
            profiles.extend(group_profiles)
        
        # 随机分配条件（B1/B2）
        profiles = self._assign_conditions(profiles)
        
        return profiles
    
    def _generate_group_profiles(
        self, 
        group: str, 
        n: int, 
        start_id: int
    ) -> List[ParticipantProfile]:
        """为特定群组生成 profiles"""
        profiles = []
        group_constraints = config.GROUP_DEFINITIONS.get(group, {})
        
        for i in range(n):
            pid = f"P{start_id + i:03d}"
            profile = self._generate_single_profile(pid, group, group_constraints)
            profiles.append(profile)
        
        return profiles
    
    def _generate_single_profile(
        self, 
        participant_id: str, 
        group: str,
        constraints: Dict[str, Tuple[int, int]]
    ) -> ParticipantProfile:
        """生成单个 profile"""
        params = {}
        
        for param, (min_val, max_val) in config.PROFILE_PARAMS.items():
            # 检查是否有群组约束
            if param in constraints:
                c_min, c_max = constraints[param]
                value = self._sample_with_noise(c_min, c_max)
            else:
                # 使用默认范围，加入小扰动
                value = self._sample_with_noise(min_val, max_val)
            
            params[param] = round(value, 2)
        
        return ParticipantProfile(
            participant_id=participant_id,
            group=group,
            condition="",  # 稍后分配
            random_seed=self.seed,
            **params
        )
    
    def _sample_with_noise(self, min_val: float, max_val: float) -> float:
        """带噪声的采样"""
        # 使用截断正态分布
        mean = (min_val + max_val) / 2
        std = (max_val - min_val) / 4
        
        value = np.random.normal(mean, std)
        # 截断到有效范围
        value = max(1, min(7, value))
        
        return value
    
    def _assign_conditions(
        self, 
        profiles: List[ParticipantProfile]
    ) -> List[ParticipantProfile]:
        """随机分配实验条件（确保平衡）"""
        from collections import defaultdict
        
        groups_profiles = defaultdict(list)
        for p in profiles:
            groups_profiles[p.group].append(p)
        
        for group, group_profiles in groups_profiles.items():
            random.shuffle(group_profiles)
            n = len(group_profiles)
            # 确保至少有一个 B1（当组内只有1人时）
            n_b1 = max(1, n // 2) if n > 0 else 0
            # 如果组内只有1人，交替分配
            if n == 1:
                # 基于组名的奇偶性决定分配
                n_b1 = 1 if hash(group) % 2 == 0 else 0
            
            for i, profile in enumerate(group_profiles):
                profile.condition = "B1" if i < n_b1 else "B2"
        
        # 全局平衡检查和调整
        b1_count = sum(1 for p in profiles if p.condition == "B1")
        b2_count = len(profiles) - b1_count
        
        # 如果不平衡，调整
        while abs(b1_count - b2_count) > 1:
            if b1_count > b2_count:
                # 找一个 B1 改成 B2
                for p in profiles:
                    if p.condition == "B1":
                        p.condition = "B2"
                        b1_count -= 1
                        b2_count += 1
                        break
            else:
                # 找一个 B2 改成 B1
                for p in profiles:
                    if p.condition == "B2":
                        p.condition = "B1"
                        b1_count += 1
                        b2_count -= 1
                        break
        
        return profiles
    
    def get_population_summary(
        self, 
        profiles: List[ParticipantProfile]
    ) -> Dict:
        """获取人群摘要统计"""
        summary = {
            "total": len(profiles),
            "by_group": {},
            "by_condition": {"B1": 0, "B2": 0},
            "param_stats": {}
        }
        
        # 按群组统计
        for p in profiles:
            if p.group not in summary["by_group"]:
                summary["by_group"][p.group] = {"total": 0, "B1": 0, "B2": 0}
            summary["by_group"][p.group]["total"] += 1
            summary["by_group"][p.group][p.condition] += 1
            summary["by_condition"][p.condition] += 1
        
        # 参数统计
        param_names = list(config.PROFILE_PARAMS.keys())
        for param in param_names:
            values = [getattr(p, param) for p in profiles]
            summary["param_stats"][param] = {
                "mean": round(np.mean(values), 2),
                "std": round(np.std(values), 2),
                "min": round(min(values), 2),
                "max": round(max(values), 2),
            }
        
        return summary


def print_population_summary(profiles: List[ParticipantProfile]):
    """打印人群摘要"""
    gen = PopulationGenerator()
    summary = gen.get_population_summary(profiles)
    
    print("\n" + "=" * 60)
    print("POPULATION SUMMARY")
    print("=" * 60)
    print(f"\nTotal participants: {summary['total']}")
    
    print("\nBy Group:")
    for group, stats in summary['by_group'].items():
        print(f"  {group}: {stats['total']} (B1: {stats['B1']}, B2: {stats['B2']})")
    
    print("\nBy Condition:")
    print(f"  B1 (Anthropomorphic): {summary['by_condition']['B1']}")
    print(f"  B2 (Tool-like): {summary['by_condition']['B2']}")
    
    print("\nProfile Parameters (Mean ± SD):")
    for param, stats in summary['param_stats'].items():
        print(f"  {param}: {stats['mean']:.2f} ± {stats['std']:.2f} [{stats['min']:.2f}-{stats['max']:.2f}]")
    
    print("=" * 60 + "\n")


if __name__ == "__main__":
    # 测试人群生成
    generator = PopulationGenerator(seed=42)
    profiles = generator.generate_population(n_total=80)
    print_population_summary(profiles)

