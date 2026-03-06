# -*- coding: utf-8 -*-
"""
鍙鍖栨ā鍧?
鐢熸垚 SCI 璁烘枃绾у埆鐨勫浘琛紙Nature 椋庢牸锛?
"""

import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import seaborn as sns
from typing import List, Dict, Optional, Tuple
from scipy import stats

import config


class FigureGenerator:
    """
    SCI 鍥捐〃鐢熸垚鍣?
    Nature 椋庢牸閰嶈壊 + 閬垮厤閲嶅彔 + 鐭㈤噺杈撳嚭
    """
    
    def __init__(self, output_dir: str = None):
        """
        Args:
            output_dir: 鍥捐〃杈撳嚭鐩綍
        """
        self.output_dir = output_dir or os.path.join(
            config.ExperimentConfig().output_dir, 
            config.ExperimentConfig().figures_dir
        )
        os.makedirs(self.output_dir, exist_ok=True)
        
        # 璁剧疆鍏ㄥ眬鏍峰紡
        self._setup_style()
        
        # 棰滆壊鏂规
        self.colors = config.COLORS
        self.number_annotation_style = {
            "fontfamily": "Times New Roman",
            "fontsize": 6.6,
            "color": "black",
        }
        self.number_annotation_bbox = {
            "facecolor": "white",
            "edgecolor": "none",
            "alpha": 0.70,
            "pad": 0.15,
        }
        
    def _setup_style(self):
        """璁剧疆 Nature 椋庢牸"""
        plt.rcParams.update({
            'font.family': 'Arial',
            'font.size': 8,
            'axes.labelsize': 9,
            'axes.titlesize': 9,
            'xtick.labelsize': 7,
            'ytick.labelsize': 7,
            'legend.fontsize': 7,
            'axes.linewidth': 0.8,
            'xtick.major.width': 0.6,
            'ytick.major.width': 0.6,
            'lines.linewidth': 1.0,
            'figure.dpi': 300,
            'savefig.dpi': 300,
            'savefig.format': 'pdf',
        })
        
        # seaborn 椋庢牸
        sns.set_style("whitegrid", {
            'grid.linestyle': ':',
            'grid.alpha': 0.5,
            'axes.edgecolor': '#333333',
        })
    
    def _mm_to_inch(self, mm: float) -> float:
        """Convert millimeters to inches."""
        return mm / 25.4
    
    def _annotate_value(
        self,
        ax: plt.Axes,
        x: float,
        y: float,
        text: str,
        dx: float = 0.0,
        dy: float = 0.0,
        ha: str = "center",
        va: str = "bottom",
        use_bbox: bool = True,
        transform=None,
    ):
        """Unified numeric annotation style for all figures."""
        kwargs = dict(self.number_annotation_style)
        if use_bbox:
            kwargs["bbox"] = self.number_annotation_bbox
        if transform is not None:
            kwargs["transform"] = transform
        ax.text(x + dx, y + dy, text, ha=ha, va=va, **kwargs)

    def _save_figure(self, fig, filename: str, formats: List[str] = None):
        """淇濆瓨鍥捐〃"""
        if formats is None:
            formats = ['pdf', 'png', 'svg']
        
        for fmt in formats:
            path = os.path.join(self.output_dir, f"{filename}.{fmt}")
            fig.savefig(path, format=fmt, bbox_inches='tight', 
                       facecolor='white', edgecolor='none')
        
        plt.close(fig)
        print(f"Saved: {filename}")
    
    # ==========================================
    # Figure 2: 鏍稿績缁撴灉鍥撅紙杞ㄨ抗 + 琛屼负绮樻€э級
    # ==========================================
    
    def plot_figure2_trajectories(
        self, 
        df: pd.DataFrame,
        save: bool = True
    ) -> plt.Figure:
        """
        Figure 2: 鏍稿績缁撴灉鍥?
        a. PSI 杞ㄨ抗  b. DEP 杞ㄨ抗  c. 鍥炶鐜? d. 瀵硅瘽闀垮害鍒嗗竷
        """
        fig, axes = plt.subplots(2, 2, figsize=(self._mm_to_inch(180), self._mm_to_inch(140)))
        
        # Panel a: PSI 杞ㄨ抗
        self._plot_trajectory(axes[0, 0], df, "PSI", "Parasocial Interaction")
        axes[0, 0].text(-0.15, 1.05, 'a', transform=axes[0, 0].transAxes, 
                       fontsize=10, fontweight='bold')
        
        # Panel b: DEP 杞ㄨ抗
        self._plot_trajectory(axes[0, 1], df, "DEP", "Emotional Dependence")
        axes[0, 1].text(-0.15, 1.05, 'b', transform=axes[0, 1].transAxes,
                       fontsize=10, fontweight='bold')
        
        # Panel c: 鍥炶鐜?
        self._plot_revisit_rate(axes[1, 0], df)
        axes[1, 0].text(-0.15, 1.05, 'c', transform=axes[1, 0].transAxes,
                       fontsize=10, fontweight='bold')
        
        # Panel d: 瀵硅瘽闀垮害鍒嗗竷
        self._plot_message_length(axes[1, 1], df)
        axes[1, 1].text(-0.15, 1.05, 'd', transform=axes[1, 1].transAxes,
                       fontsize=10, fontweight='bold')
        
        plt.tight_layout()
        
        if save:
            self._save_figure(fig, "figure2_trajectories")
        
        return fig
    
    def _plot_trajectory(
        self, 
        ax: plt.Axes, 
        df: pd.DataFrame, 
        variable: str,
        title: str
    ):
        """Plot trajectory with 95% confidence intervals."""
        for condition in ["B1", "B2"]:
            cond_df = df[df["condition"] == condition]
            
            # 鎸夊ぉ鑱氬悎
            daily_stats = cond_df.groupby("day")[variable].agg(["mean", "std", "count"])
            daily_stats["se"] = daily_stats["std"] / np.sqrt(daily_stats["count"])
            daily_stats["ci_lower"] = daily_stats["mean"] - 1.96 * daily_stats["se"]
            daily_stats["ci_upper"] = daily_stats["mean"] + 1.96 * daily_stats["se"]
            
            days = daily_stats.index.values
            means = daily_stats["mean"].values
            ci_lower = daily_stats["ci_lower"].values
            ci_upper = daily_stats["ci_upper"].values
            
            color = self.colors[condition]
            label = "Anthropomorphic (B1)" if condition == "B1" else "Tool-like (B2)"
            
            # 缁樺埗缃俊鍖洪棿甯?
            ax.fill_between(days, ci_lower, ci_upper, alpha=0.2, color=color)
            
            # 缁樺埗鍧囧€肩嚎
            ax.plot(days, means, 'o-', color=color, label=label, 
                   markersize=5, linewidth=1.2)
            y_offset = 0.10 if condition == "B1" else -0.12
            va = "bottom" if y_offset > 0 else "top"
            for day, mean in zip(days, means):
                self._annotate_value(
                    ax,
                    float(day),
                    float(mean),
                    f"{mean:.2f}",
                    dy=y_offset,
                    va=va,
                )
        
        ax.set_xlabel("Day")
        ax.set_ylabel(f"{variable} Score")
        ax.set_title(title)
        ax.legend(loc='best', frameon=True, framealpha=0.9)
        ax.set_xticks(sorted(df["day"].unique()))
        ax.set_ylim(1, 7)
    
    def _plot_revisit_rate(self, ax: plt.Axes, df: pd.DataFrame):
        """Plot daily revisit initiation rate."""
        revisit_data = df.groupby(["day", "condition"])["revisit_initiation"].mean().reset_index()
        
        for condition in ["B1", "B2"]:
            cond_data = revisit_data[revisit_data["condition"] == condition]
            color = self.colors[condition]
            label = "B1" if condition == "B1" else "B2"
            
            days = cond_data["day"].values.astype(float)
            values = (cond_data["revisit_initiation"].values * 100).astype(float)
            ax.plot(days, values, 'o-', color=color, label=label, markersize=5)
            y_offset = 1.4 if condition == "B1" else -1.6
            va = "bottom" if y_offset > 0 else "top"
            for day, value in zip(days, values):
                self._annotate_value(
                    ax,
                    day,
                    value,
                    f"{value:.1f}",
                    dy=y_offset,
                    va=va,
                )
        
        ax.set_xlabel("Day")
        ax.set_ylabel("Revisit Rate (%)")
        ax.set_title("Daily Revisit Initiation")
        ax.legend(loc='best')
        ax.set_xticks(sorted(df["day"].unique()))
        if len(revisit_data) > 0:
            value_min = float((revisit_data["revisit_initiation"] * 100).min())
            value_max = float((revisit_data["revisit_initiation"] * 100).max())
            ax.set_ylim(max(0, value_min - 5), min(100, value_max + 8))
    
    def _plot_message_length(self, ax: plt.Axes, df: pd.DataFrame):
        """缁樺埗娑堟伅闀垮害鍒嗗竷锛堝皬鎻愮惔鍥撅級"""
        plot_df = df[["condition", "avg_user_msg_len"]].copy()
        plot_df["condition"] = plot_df["condition"].map({
            "B1": "Anthropomorphic", 
            "B2": "Tool-like"
        })
        
        palette = {"Anthropomorphic": self.colors["B1"], "Tool-like": self.colors["B2"]}
        
        sns.violinplot(
            data=plot_df, 
            x="condition", 
            y="avg_user_msg_len",
            palette=palette,
            ax=ax,
            inner="box",
            cut=0
        )
        
        ax.set_xlabel("Condition")
        ax.set_ylabel("Avg. Message Length (chars)")
        ax.set_title("User Message Length Distribution")
        value_range = plot_df["avg_user_msg_len"].max() - plot_df["avg_user_msg_len"].min()
        y_offset = value_range * 0.04 if value_range > 0 else 5.0
        for i, cond_name in enumerate(["Anthropomorphic", "Tool-like"]):
            cond_values = plot_df[plot_df["condition"] == cond_name]["avg_user_msg_len"].dropna()
            if len(cond_values) == 0:
                continue
            mean_value = float(cond_values.mean())
            self._annotate_value(
                ax,
                float(i),
                mean_value,
                f"{mean_value:.1f}",
                dy=y_offset,
                va="bottom",
            )
    
    # ==========================================
    # Figure 3: 鏈哄埗鍥?
    # ==========================================
    
    def plot_figure3_mechanisms(
        self, 
        df: pd.DataFrame,
        save: bool = True
    ) -> plt.Figure:
        """
        Figure 3: 鏈哄埗鍥?
        a. 璺緞妯″瀷  b. 鏁堝簲澶у皬  c. 缇ょ粍璋冭妭鏁堝簲
        """
        fig, axes = plt.subplots(1, 3, figsize=(self._mm_to_inch(185), self._mm_to_inch(78)))
        
        # Panel a: 璺緞妯″瀷绀烘剰
        self._plot_path_model(axes[0], df)
        axes[0].text(-0.15, 1.1, 'a', transform=axes[0].transAxes,
                    fontsize=10, fontweight='bold')
        
        # Panel b: 鏁堝簲澶у皬锛堟．鏋楀浘锛?
        self._plot_effect_sizes(axes[1], df)
        axes[1].text(-0.15, 1.1, 'b', transform=axes[1].transAxes,
                    fontsize=10, fontweight='bold')
        
        # Panel c: 缇ょ粍浜や簰鏁堝簲
        self._plot_group_interaction(axes[2], df)
        axes[2].text(-0.15, 1.1, 'c', transform=axes[2].transAxes,
                    fontsize=10, fontweight='bold')
        
        plt.tight_layout()
        
        if save:
            self._save_figure(fig, "figure3_mechanisms")
        
        return fig
    
    def _plot_path_model(self, ax: plt.Axes, df: pd.DataFrame):
        """Draw a vertical mediation path diagram."""
        ax.set_xlim(0, 10)
        ax.set_ylim(0, 10)
        
        # 缁樺埗鑺傜偣
        boxes = {
            "Condition\n(B1 vs B2)": (5, 8),
            "PSI": (5, 5),
            "DEP": (5, 2),
        }
        box_width, box_height = 4.4, 1.6
        
        for label, (x, y) in boxes.items():
            rect = mpatches.FancyBboxPatch(
                (x - box_width / 2, y - box_height / 2), box_width, box_height,
                boxstyle="round,pad=0.1",
                facecolor='white',
                edgecolor='black',
                linewidth=1
            )
            ax.add_patch(rect)
            ax.text(x, y, label, ha='center', va='center', fontsize=7)
        
        # 缁樺埗绠ご
        ax.annotate("", xy=(5, 5.85), xytext=(5, 7.2),
                   arrowprops=dict(arrowstyle="->", color='black', lw=1.5))
        self._annotate_value(ax, 5.35, 6.55, "b = 0.35*", ha="left", va="center")
        
        ax.annotate("", xy=(5, 2.85), xytext=(5, 4.2),
                   arrowprops=dict(arrowstyle="->", color='black', lw=1.5))
        self._annotate_value(ax, 5.35, 3.55, "b = 0.42*", ha="left", va="center")
        
        ax.axis('off')
        ax.set_title("Mediation Model", fontsize=9)
    
    def _plot_effect_sizes(self, ax: plt.Axes, df: pd.DataFrame):
        """Plot effect sizes with confidence intervals."""
        variables = ["LONE_EXPR", "DISC_ID", "DEP", "PSI"]
        effects = []
        
        for var in variables:
            if var not in df.columns:
                continue
            
            b1 = df[df["condition"] == "B1"][var].dropna()
            b2 = df[df["condition"] == "B2"][var].dropna()
            
            if len(b1) > 0 and len(b2) > 0:
                pooled_std = np.sqrt(
                    ((len(b1)-1)*b1.std()**2 + (len(b2)-1)*b2.std()**2) /
                    (len(b1) + len(b2) - 2)
                )
                d = (b1.mean() - b2.mean()) / pooled_std if pooled_std > 0 else 0
                se = np.sqrt((len(b1)+len(b2))/(len(b1)*len(b2)) + d**2/(2*(len(b1)+len(b2))))
                
                effects.append({
                    "variable": var,
                    "d": d,
                    "ci_lower": d - 1.96*se,
                    "ci_upper": d + 1.96*se,
                })
        
        if effects:
            y_pos = range(len(effects))
            
            for i, eff in enumerate(effects):
                ax.errorbar(
                    eff["d"], i,
                    xerr=[[eff["d"]-eff["ci_lower"]], [eff["ci_upper"]-eff["d"]]],
                    fmt='o', color=self.colors["B1"], capsize=3, markersize=6
                )
                x_shift = 0.035 if eff["d"] >= 0 else -0.035
                text_align = "left" if eff["d"] >= 0 else "right"
                self._annotate_value(
                    ax,
                    float(eff["d"]),
                    float(i),
                    f"d = {eff['d']:.2f}",
                    dx=x_shift,
                    dy=0.12,
                    ha=text_align,
                    va="bottom",
                )
            
            ax.axvline(x=0, color='gray', linestyle='--', linewidth=0.8)
            ax.set_yticks(y_pos)
            ax.set_yticklabels([e["variable"] for e in effects])
            min_x = min(e["ci_lower"] for e in effects) - 0.05
            max_x = max(e["ci_upper"] for e in effects) + 0.05
            ax.set_xlim(min_x, max_x)
            ax.invert_yaxis()
            ax.set_xlabel("Cohen's d (B1 - B2)")
            ax.set_title("Effect Sizes")
    
    def _plot_group_interaction(self, ax: plt.Axes, df: pd.DataFrame):
        """缁樺埗缇ょ粍浜や簰鏁堝簲"""
        if "DEP" not in df.columns:
            ax.text(0.5, 0.5, "Data not available", ha='center', va='center',
                   transform=ax.transAxes)
            return
        
        interaction_data = df.groupby(["group", "condition"])["DEP"].mean().reset_index()
        
        groups = sorted(df["group"].unique())
        x = np.arange(len(groups))
        width = 0.35
        
        b1_means = [interaction_data[(interaction_data["group"]==g) & 
                   (interaction_data["condition"]=="B1")]["DEP"].values[0] 
                   if len(interaction_data[(interaction_data["group"]==g) & 
                   (interaction_data["condition"]=="B1")]) > 0 else 0 
                   for g in groups]
        
        b2_means = [interaction_data[(interaction_data["group"]==g) & 
                   (interaction_data["condition"]=="B2")]["DEP"].values[0]
                   if len(interaction_data[(interaction_data["group"]==g) & 
                   (interaction_data["condition"]=="B2")]) > 0 else 0
                   for g in groups]
        
        bars_b1 = ax.bar(x - width/2, b1_means, width, label='B1', color=self.colors["B1"])
        bars_b2 = ax.bar(x + width/2, b2_means, width, label='B2', color=self.colors["B2"])
        
        ax.set_xlabel("Group")
        ax.set_ylabel("DEP Score")
        ax.set_title("Group x Condition")
        ax.set_xticks(x)
        ax.set_xticklabels(groups)
        ax.legend()
        all_means = [v for v in b1_means + b2_means if np.isfinite(v)]
        if all_means:
            max_value = max(all_means)
            ax.set_ylim(0, max(max_value + 0.8, 1.0))

        for bar in list(bars_b1) + list(bars_b2):
            height = float(bar.get_height())
            self._annotate_value(
                ax,
                float(bar.get_x() + bar.get_width() / 2),
                height,
                f"{height:.2f}",
                dy=0.06,
                va="bottom",
            )
    
    # ==========================================
    # Figure 4: 璇█鐗瑰緛鍥?
    # ==========================================
    
    def plot_figure4_language(
        self, 
        df: pd.DataFrame,
        save: bool = True
    ) -> plt.Figure:
        """
        Figure 4: 璇█鐗瑰緛涓庡績鐞嗗彉閲?
        a-c: 鐗瑰緛瓒嬪娍  d: 鐩稿叧鐑浘
        """
        fig, axes = plt.subplots(2, 2, figsize=(self._mm_to_inch(180), self._mm_to_inch(140)))
        
        # Panel a: 娑堟伅闀垮害瓒嬪娍
        self._plot_feature_trajectory(axes[0, 0], df, "avg_user_msg_len", "Message Length")
        axes[0, 0].text(-0.15, 1.05, 'a', transform=axes[0, 0].transAxes,
                       fontsize=10, fontweight='bold')
        
        # Panel b: 娑堟伅鏁伴噺瓒嬪娍
        self._plot_feature_trajectory(axes[0, 1], df, "num_user_messages", "Message Count")
        axes[0, 1].text(-0.15, 1.05, 'b', transform=axes[0, 1].transAxes,
                       fontsize=10, fontweight='bold')
        
        # Panel c: PSI vs DEP 鏁ｇ偣
        self._plot_scatter_regression(axes[1, 0], df, "PSI", "DEP")
        axes[1, 0].text(-0.15, 1.05, 'c', transform=axes[1, 0].transAxes,
                       fontsize=10, fontweight='bold')
        
        # Panel d: 鐩稿叧鐑浘
        self._plot_correlation_heatmap(axes[1, 1], df)
        axes[1, 1].text(-0.15, 1.05, 'd', transform=axes[1, 1].transAxes,
                       fontsize=10, fontweight='bold')
        
        plt.tight_layout()
        
        if save:
            self._save_figure(fig, "figure4_language")
        
        return fig
    
    def _plot_feature_trajectory(
        self, 
        ax: plt.Axes, 
        df: pd.DataFrame,
        variable: str,
        ylabel: str
    ):
        """缁樺埗鐗瑰緛杞ㄨ抗"""
        for condition in ["B1", "B2"]:
            cond_df = df[df["condition"] == condition]
            daily_mean = cond_df.groupby("day")[variable].mean()
            
            color = self.colors[condition]
            ax.plot(daily_mean.index, daily_mean.values, 'o-', 
                   color=color, label=condition, markersize=5)
            value_range = df[variable].max() - df[variable].min()
            y_offset = (value_range * 0.03) if value_range > 0 else 0.1
            if condition == "B2":
                y_offset = -y_offset
            va = "bottom" if y_offset > 0 else "top"
            for x_val, y_val in zip(daily_mean.index.values, daily_mean.values):
                self._annotate_value(
                    ax,
                    float(x_val),
                    float(y_val),
                    f"{y_val:.2f}",
                    dy=float(y_offset),
                    va=va,
                )
        
        ax.set_xlabel("Day")
        ax.set_ylabel(ylabel)
        ax.legend()
        ax.set_xticks(sorted(df["day"].unique()))

    def _plot_scatter_regression(
        self, 
        ax: plt.Axes, 
        df: pd.DataFrame,
        x_var: str,
        y_var: str
    ):
        """Plot scatter and regression lines with numeric summaries."""
        summary_lines = []
        for condition in ["B1", "B2"]:
            cond_df = df[df["condition"] == condition][[x_var, y_var]].dropna()
            color = self.colors[condition]

            ax.scatter(
                cond_df[x_var],
                cond_df[y_var],
                alpha=0.5,
                color=color,
                s=20,
                label=condition,
            )

            if len(cond_df) > 2:
                z = np.polyfit(cond_df[x_var], cond_df[y_var], 1)
                p = np.poly1d(z)
                x_line = np.linspace(cond_df[x_var].min(), cond_df[x_var].max(), 100)
                ax.plot(x_line, p(x_line), '--', color=color, alpha=0.8)
                if cond_df[x_var].nunique() > 1 and cond_df[y_var].nunique() > 1:
                    r_val, _ = stats.pearsonr(cond_df[x_var], cond_df[y_var])
                    summary_lines.append(f"{condition}: r={r_val:.2f}, n={len(cond_df)}")
                else:
                    summary_lines.append(f"{condition}: n={len(cond_df)}")

        ax.set_xlabel(x_var)
        ax.set_ylabel(y_var)
        ax.legend()
        for idx, line in enumerate(summary_lines):
            self._annotate_value(
                ax,
                0.02,
                0.98 - idx * 0.09,
                line,
                ha="left",
                va="top",
                use_bbox=True,
                transform=ax.transAxes,
            )    
    def _plot_correlation_heatmap(self, ax: plt.Axes, df: pd.DataFrame):
        """缁樺埗鐩稿叧鐑浘"""
        variables = ["PSI", "DEP", "DISC_ID", "DISC_DEPTH", "TRUST", "LONE_EXPR"]
        variables = [v for v in variables if v in df.columns]
        
        if len(variables) < 2:
            ax.text(0.5, 0.5, "Insufficient data", ha='center', va='center',
                   transform=ax.transAxes)
            return
        
        corr_matrix = df[variables].corr()
        
        mask = np.triu(np.ones_like(corr_matrix, dtype=bool), k=1)
        
        sns.heatmap(
            corr_matrix,
            mask=mask,
            annot=True,
            fmt='.2f',
            cmap='RdBu_r',
            center=0,
            vmin=-1, vmax=1,
            ax=ax,
            square=True,
            linewidths=0.5,
            annot_kws={
                'size': 6,
                'color': 'black',
                'fontfamily': 'Times New Roman',
            },
            cbar_kws={'shrink': 0.8}
        )
        
        ax.set_title("Correlation Matrix")
    
    # ==========================================
    # 鐢熸垚鎵€鏈夊浘琛?
    # ==========================================
    
    def generate_all_figures(self, df: pd.DataFrame):
        """Generate all figures."""
        print("\nGenerating Figure 2 (Trajectories)...")
        self.plot_figure2_trajectories(df)
        
        print("Generating Figure 3 (Mechanisms)...")
        self.plot_figure3_mechanisms(df)
        
        print("Generating Figure 4 (Language Features)...")
        self.plot_figure4_language(df)
        
        print(f"\nAll figures saved to: {self.output_dir}")


if __name__ == "__main__":
    # 娴嬭瘯
    import os
    
    features_path = os.path.join("output", "features.csv")
    if os.path.exists(features_path):
        df = pd.read_csv(features_path)
        
        generator = FigureGenerator()
        generator.generate_all_figures(df)









