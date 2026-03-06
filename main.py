# -*- coding: utf-8 -*-
"""
心理学模拟实验主程序
模拟"用户—对话式AI"多日互动过程

用法:
    python main.py                    # 运行小规模测试（4人 x 2天）
    python main.py --full             # 运行完整实验（80人 x 7天）
    python main.py --n 20 --days 3    # 自定义参数
    python main.py --analyze          # 仅运行分析（需要已有数据）
    python main.py --figures          # 仅生成图表（需要已有数据）
"""

import os
import sys
import argparse
import json
from datetime import datetime

# 添加项目根目录到 path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import config
from orchestrator import Orchestrator
from population import PopulationGenerator, print_population_summary
from analysis import StatisticalAnalyzer, FigureGenerator


def parse_args():
    """解析命令行参数"""
    parser = argparse.ArgumentParser(
        description="Psychology Simulation Experiment: User-AI Interaction Study"
    )
    
    parser.add_argument(
        "--full", 
        action="store_true",
        help="Run full experiment (80 participants x 7 days)"
    )
    
    parser.add_argument(
        "-n", "--n-participants",
        type=int,
        default=4,
        help="Number of participants (default: 4 for testing)"
    )
    
    parser.add_argument(
        "-d", "--days",
        type=int,
        default=2,
        help="Number of days (default: 2 for testing)"
    )
    
    parser.add_argument(
        "-s", "--seed",
        type=int,
        default=42,
        help="Random seed for reproducibility"
    )
    
    parser.add_argument(
        "--analyze",
        action="store_true",
        help="Run analysis only (requires existing data)"
    )
    
    parser.add_argument(
        "--figures",
        action="store_true",
        help="Generate figures only (requires existing data)"
    )
    
    parser.add_argument(
        "-o", "--output-dir",
        type=str,
        default="output",
        help="Output directory"
    )
    
    parser.add_argument(
        "--no-resume",
        action="store_true",
        help="Start fresh instead of resuming from previous progress"
    )
    
    parser.add_argument(
        "--clean",
        action="store_true",
        help="Clean output directory before running"
    )
    
    parser.add_argument(
        "--expand",
        action="store_true",
        help="Expand participants on existing data (add more participants)"
    )
    
    return parser.parse_args()


def clean_output_dir(output_dir: str):
    """清理输出目录"""
    import shutil
    if os.path.exists(output_dir):
        shutil.rmtree(output_dir)
        print(f"  Cleaned output directory: {output_dir}")
    os.makedirs(output_dir, exist_ok=True)


def run_simulation(n_participants: int, n_days: int, seed: int, output_dir: str, resume: bool = True, expand: bool = False):
    """运行模拟实验"""
    print("\n" + "=" * 70)
    print("  PSYCHOLOGY SIMULATION EXPERIMENT")
    print("  User-AI Multi-day Interaction Study")
    print("=" * 70)
    print(f"\n  Start Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"  Target Participants: {n_participants}")
    print(f"  Days: {n_days}")
    print(f"  Seed: {seed}")
    print(f"  Output: {output_dir}")
    print(f"  Resume: {resume}")
    print(f"  Expand: {expand}")
    print("=" * 70 + "\n")
    
    # 创建配置
    exp_config = config.ExperimentConfig(
        n_participants=n_participants,
        n_days=n_days,
        output_dir=output_dir,
    )
    exp_config.current_seed = seed
    
    # 创建调度器并运行
    orchestrator = Orchestrator(exp_config)
    features_df = orchestrator.run_experiment(
        n_participants=n_participants,
        n_days=n_days,
        seed=seed,
        resume=resume,
        expand=expand
    )
    
    return features_df


def run_analysis(output_dir: str):
    """运行统计分析"""
    features_path = os.path.join(output_dir, "features.csv")
    
    if not os.path.exists(features_path):
        print(f"Error: Features file not found at {features_path}")
        print("Please run the simulation first.")
        return None
    
    print("\n" + "=" * 70)
    print("  STATISTICAL ANALYSIS")
    print("=" * 70 + "\n")
    
    analyzer = StatisticalAnalyzer(features_path)
    
    # 描述性统计
    print("\n--- Descriptive Statistics by Day ---")
    desc_df = analyzer.descriptive_by_day()
    print(desc_df.to_string(index=False))
    
    # 保存描述性统计
    desc_df.to_csv(os.path.join(output_dir, "descriptive_stats.csv"), index=False)
    
    # 条件效应
    print("\n--- Condition Effects (B1 vs B2) ---")
    effects_df = analyzer.condition_effects_all_days()
    
    # 显示主要结果
    summary_effects = effects_df[effects_df["day"] == "all"][
        ["variable", "b1_mean", "b2_mean", "cohens_d", "p_value", "significant"]
    ]
    print(summary_effects.to_string(index=False))
    
    # 保存效应结果
    effects_df.to_csv(os.path.join(output_dir, "condition_effects.csv"), index=False)
    
    # 相关矩阵
    print("\n--- Correlation Matrix ---")
    corr_df, p_df = analyzer.correlation_matrix()
    print(corr_df.round(2).to_string())
    corr_df.to_csv(os.path.join(output_dir, "correlation_matrix.csv"))
    
    # 轨迹分析
    print("\n--- Trajectory Analysis ---")
    for var in ["PSI", "DEP"]:
        if var in analyzer.df.columns:
            for cond in ["B1", "B2"]:
                result = analyzer.trajectory_change(var, cond)
                sig = "*" if result["significant_trend"] else ""
                print(f"  {var} ({cond}): slope={result['slope']:.3f}{sig}, p={result['p_value']:.3f}")
    
    # 生成完整报告
    report = analyzer.generate_full_report()
    with open(os.path.join(output_dir, "analysis_report.json"), "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False, default=str)
    
    print(f"\n  Analysis results saved to: {output_dir}")
    
    return analyzer


def generate_figures(output_dir: str):
    """生成图表"""
    features_path = os.path.join(output_dir, "features.csv")
    
    if not os.path.exists(features_path):
        print(f"Error: Features file not found at {features_path}")
        return
    
    print("\n" + "=" * 70)
    print("  GENERATING FIGURES (SCI/Nature Style)")
    print("=" * 70 + "\n")
    
    import pandas as pd
    df = pd.read_csv(features_path)
    
    figures_dir = os.path.join(output_dir, "figures")
    generator = FigureGenerator(figures_dir)
    generator.generate_all_figures(df)
    
    print(f"\n  Figures saved to: {figures_dir}")


def main():
    """主函数"""
    args = parse_args()
    
    # 确定参数
    if args.full:
        n_participants = 80
        n_days = 7
    else:
        n_participants = args.n_participants
        n_days = args.days
    
    output_dir = args.output_dir
    seed = args.seed
    
    # 仅分析模式
    if args.analyze:
        run_analysis(output_dir)
        return
    
    # 仅图表模式
    if args.figures:
        generate_figures(output_dir)
        return
    
    # 是否续跑
    resume = not args.no_resume
    expand = args.expand
    
    # 清理输出目录
    if args.clean:
        clean_output_dir(output_dir)
    
    # 完整流程：模拟 -> 分析 -> 图表
    mode_str = "EXPAND" if expand else ("RESUME" if resume else "NEW")
    print("\n" + "=" * 70)
    print(f"  FULL PIPELINE: Simulation -> Analysis -> Figures ({mode_str})")
    print("=" * 70)
    
    # Step 1: 运行模拟
    features_df = run_simulation(n_participants, n_days, seed, output_dir, resume=resume, expand=expand)
    
    if features_df is not None and len(features_df) > 0:
        # Step 2: 运行分析
        run_analysis(output_dir)
        
        # Step 3: 生成图表
        generate_figures(output_dir)
    
    print("\n" + "=" * 70)
    print("  PIPELINE COMPLETED")
    print(f"  End Time: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 70 + "\n")


if __name__ == "__main__":
    main()

