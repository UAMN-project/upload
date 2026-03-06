# -*- coding: utf-8 -*-
"""
统计分析模块
实现心理学研究取向的分析方案
"""

import pandas as pd
import numpy as np
from scipy import stats
from typing import Dict, List, Any, Tuple, Optional
import warnings

import config


class StatisticalAnalyzer:
    """统计分析器"""
    
    def __init__(self, features_path: str = None):
        """
        Args:
            features_path: features.csv 路径
        """
        self.features_path = features_path
        self.df = None
        
        if features_path:
            self.load_data(features_path)
    
    def load_data(self, path: str):
        """加载数据"""
        self.df = pd.read_csv(path)
        print(f"Loaded {len(self.df)} records from {path}")
        return self.df
    
    def set_data(self, df: pd.DataFrame):
        """直接设置数据"""
        self.df = df
        return self
    
    # ==========================================
    # 9.1 描述性统计
    # ==========================================
    
    def descriptive_by_day(self, variables: List[str] = None) -> pd.DataFrame:
        """
        按天计算描述性统计
        
        Args:
            variables: 要分析的变量列表
            
        Returns:
            描述性统计 DataFrame
        """
        if variables is None:
            variables = config.CODING_DIMENSIONS + [
                "avg_user_msg_len", "revisit_initiation"
            ]
        
        results = []
        
        for var in variables:
            if var not in self.df.columns:
                continue
                
            for condition in ["B1", "B2"]:
                cond_df = self.df[self.df["condition"] == condition]
                
                for day in sorted(self.df["day"].unique()):
                    day_df = cond_df[cond_df["day"] == day]
                    
                    if len(day_df) == 0:
                        continue
                    
                    values = day_df[var].dropna()
                    
                    results.append({
                        "variable": var,
                        "condition": condition,
                        "day": day,
                        "n": len(values),
                        "mean": values.mean(),
                        "std": values.std(),
                        "se": values.std() / np.sqrt(len(values)) if len(values) > 0 else 0,
                        "ci_lower": values.mean() - 1.96 * values.std() / np.sqrt(len(values)) if len(values) > 0 else 0,
                        "ci_upper": values.mean() + 1.96 * values.std() / np.sqrt(len(values)) if len(values) > 0 else 0,
                    })
        
        return pd.DataFrame(results)
    
    def descriptive_by_group(self, variables: List[str] = None) -> pd.DataFrame:
        """按群组计算描述性统计"""
        if variables is None:
            variables = config.CODING_DIMENSIONS
        
        results = []
        
        for var in variables:
            if var not in self.df.columns:
                continue
                
            for group in sorted(self.df["group"].unique()):
                for condition in ["B1", "B2"]:
                    subset = self.df[
                        (self.df["group"] == group) & 
                        (self.df["condition"] == condition)
                    ]
                    
                    if len(subset) == 0:
                        continue
                    
                    values = subset[var].dropna()
                    
                    results.append({
                        "variable": var,
                        "group": group,
                        "condition": condition,
                        "n": len(values),
                        "mean": values.mean(),
                        "std": values.std(),
                    })
        
        return pd.DataFrame(results)
    
    # ==========================================
    # 9.2 条件效应检验
    # ==========================================
    
    def condition_effect_ttest(
        self, 
        variable: str,
        day: int = None
    ) -> Dict[str, Any]:
        """
        条件效应 t 检验（B1 vs B2）
        
        Args:
            variable: 变量名
            day: 指定天数（None 表示所有天）
            
        Returns:
            t检验结果字典
        """
        df = self.df.copy()
        
        if day is not None:
            df = df[df["day"] == day]
        
        b1_values = df[df["condition"] == "B1"][variable].dropna()
        b2_values = df[df["condition"] == "B2"][variable].dropna()
        
        # 独立样本 t 检验
        t_stat, p_value = stats.ttest_ind(b1_values, b2_values)
        
        # Cohen's d 效应量
        pooled_std = np.sqrt(
            ((len(b1_values) - 1) * b1_values.std()**2 + 
             (len(b2_values) - 1) * b2_values.std()**2) /
            (len(b1_values) + len(b2_values) - 2)
        )
        cohens_d = (b1_values.mean() - b2_values.mean()) / pooled_std if pooled_std > 0 else 0
        
        return {
            "variable": variable,
            "day": day,
            "b1_mean": b1_values.mean(),
            "b1_std": b1_values.std(),
            "b1_n": len(b1_values),
            "b2_mean": b2_values.mean(),
            "b2_std": b2_values.std(),
            "b2_n": len(b2_values),
            "t_statistic": t_stat,
            "p_value": p_value,
            "cohens_d": cohens_d,
            "significant": p_value < 0.05,
        }
    
    def condition_effects_all_days(
        self, 
        variables: List[str] = None
    ) -> pd.DataFrame:
        """所有天数的条件效应"""
        if variables is None:
            variables = config.CODING_DIMENSIONS
        
        results = []
        
        for var in variables:
            if var not in self.df.columns:
                continue
            
            # 总体效应
            overall = self.condition_effect_ttest(var)
            overall["day"] = "all"
            results.append(overall)
            
            # 每天效应
            for day in sorted(self.df["day"].unique()):
                result = self.condition_effect_ttest(var, day=day)
                results.append(result)
        
        return pd.DataFrame(results)
    
    # ==========================================
    # 9.3 混合效应模型（简化版）
    # ==========================================
    
    def mixed_effects_simple(
        self, 
        dv: str,
        predictors: List[str] = None
    ) -> Dict[str, Any]:
        """
        简化版混合效应分析
        使用 OLS 近似，真实研究应使用 statsmodels mixedlm
        
        Args:
            dv: 因变量
            predictors: 预测变量
            
        Returns:
            分析结果
        """
        try:
            import statsmodels.api as sm
            from statsmodels.formula.api import ols, mixedlm
        except ImportError:
            return {"error": "statsmodels not available"}
        
        df = self.df.copy()
        
        # 编码条件变量
        df["condition_code"] = (df["condition"] == "B1").astype(int)
        
        # 简化模型：OLS with day and condition
        try:
            formula = f"{dv} ~ condition_code * day"
            model = ols(formula, data=df).fit()
            
            return {
                "dv": dv,
                "r_squared": model.rsquared,
                "adj_r_squared": model.rsquared_adj,
                "f_statistic": model.fvalue,
                "f_pvalue": model.f_pvalue,
                "coefficients": model.params.to_dict(),
                "pvalues": model.pvalues.to_dict(),
                "summary": str(model.summary()),
            }
        except Exception as e:
            return {"error": str(e)}
    
    # ==========================================
    # 9.4 相关分析
    # ==========================================
    
    def correlation_matrix(
        self, 
        variables: List[str] = None
    ) -> Tuple[pd.DataFrame, pd.DataFrame]:
        """
        计算相关矩阵
        
        Returns:
            (相关系数矩阵, p值矩阵)
        """
        if variables is None:
            variables = config.CODING_DIMENSIONS + [
                "avg_user_msg_len", "revisit_initiation",
                "num_user_messages", "total_user_chars"
            ]
        
        # 过滤存在的变量
        variables = [v for v in variables if v in self.df.columns]
        
        df_subset = self.df[variables].dropna()
        
        n = len(variables)
        corr_matrix = np.zeros((n, n))
        p_matrix = np.zeros((n, n))
        
        for i, var1 in enumerate(variables):
            for j, var2 in enumerate(variables):
                if i == j:
                    corr_matrix[i, j] = 1.0
                    p_matrix[i, j] = 0.0
                else:
                    r, p = stats.pearsonr(df_subset[var1], df_subset[var2])
                    corr_matrix[i, j] = r
                    p_matrix[i, j] = p
        
        corr_df = pd.DataFrame(corr_matrix, index=variables, columns=variables)
        p_df = pd.DataFrame(p_matrix, index=variables, columns=variables)
        
        return corr_df, p_df
    
    # ==========================================
    # 9.5 轨迹变化检验
    # ==========================================
    
    def trajectory_change(
        self, 
        variable: str,
        condition: str = None
    ) -> Dict[str, Any]:
        """
        检验变量随时间的变化趋势
        
        Args:
            variable: 变量名
            condition: 条件（None表示不区分）
            
        Returns:
            趋势分析结果
        """
        df = self.df.copy()
        
        if condition:
            df = df[df["condition"] == condition]
        
        # 按天聚合
        daily_means = df.groupby("day")[variable].mean()
        
        # 线性回归检验趋势
        days = daily_means.index.values
        values = daily_means.values
        
        slope, intercept, r_value, p_value, std_err = stats.linregress(days, values)
        
        return {
            "variable": variable,
            "condition": condition or "all",
            "slope": slope,
            "intercept": intercept,
            "r_squared": r_value ** 2,
            "p_value": p_value,
            "std_err": std_err,
            "trend": "increasing" if slope > 0 else "decreasing",
            "significant_trend": p_value < 0.05,
            "daily_means": daily_means.to_dict(),
        }
    
    def generate_full_report(self) -> Dict[str, Any]:
        """生成完整分析报告"""
        report = {
            "descriptive_by_day": self.descriptive_by_day().to_dict("records"),
            "descriptive_by_group": self.descriptive_by_group().to_dict("records"),
            "condition_effects": self.condition_effects_all_days().to_dict("records"),
        }
        
        # 相关矩阵
        corr_df, p_df = self.correlation_matrix()
        report["correlation_matrix"] = corr_df.to_dict()
        
        # 轨迹分析
        report["trajectories"] = {}
        for var in config.CODING_DIMENSIONS[:4]:  # 主要变量
            if var in self.df.columns:
                report["trajectories"][var] = {
                    "B1": self.trajectory_change(var, "B1"),
                    "B2": self.trajectory_change(var, "B2"),
                }
        
        return report


if __name__ == "__main__":
    # 测试
    import os
    
    features_path = os.path.join("output", "features.csv")
    if os.path.exists(features_path):
        analyzer = StatisticalAnalyzer(features_path)
        
        print("\n=== Descriptive Statistics by Day ===")
        desc = analyzer.descriptive_by_day(["PSI", "DEP"])
        print(desc.head(20))
        
        print("\n=== Condition Effects ===")
        effects = analyzer.condition_effects_all_days(["PSI", "DEP"])
        print(effects)

