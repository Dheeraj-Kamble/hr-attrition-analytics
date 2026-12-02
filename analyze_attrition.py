from __future__ import annotations

import shutil
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


HERE = Path(__file__).resolve()
if HERE.parent.name == "python":
    ROOT = HERE.parents[1]
    SOURCE = ROOT / "data" / "employee_attrition_kaggle.csv"
else:
    ROOT = HERE.parents[1] / "outputs" / "HR-Attrition-Portfolio"
    SOURCE = HERE.parents[1] / "outputs" / "HR-Analytics-Employee-Attrition" / "employee_attrition_kaggle.csv"
DATA = ROOT / "data"
VISUALS = ROOT / "visuals"

INK = "#17252B"
MUTED = "#66777E"
GRID = "#E3E9E7"
TEAL = "#267C78"
RED = "#C85A50"
GOLD = "#D5A04F"
PAPER = "#F6F7F3"
WHITE = "#FFFFFF"


def load_data() -> pd.DataFrame:
    df = pd.read_csv(DATA / SOURCE.name)
    numeric = [
        "Age", "DailyRate", "DistanceFromHome", "Education", "EnvironmentSatisfaction",
        "HourlyRate", "JobInvolvement", "JobLevel", "JobSatisfaction", "MonthlyIncome",
        "MonthlyRate", "NumCompaniesWorked", "PercentSalaryHike", "PerformanceRating",
        "RelationshipSatisfaction", "StandardHours", "StockOptionLevel", "TotalWorkingYears",
        "TrainingTimesLastYear", "WorkLifeBalance", "YearsAtCompany", "YearsInCurrentRole",
        "YearsSinceLastPromotion", "YearsWithCurrManager", "EmployeeNumber",
    ]
    for col in numeric:
        df[col] = pd.to_numeric(df[col], errors="coerce")
    df["AttritionFlag"] = (df["Attrition"].str.strip().str.lower() == "yes").astype(int)
    return df


def rate_table(df: pd.DataFrame, column: str, order=None) -> pd.DataFrame:
    out = df.groupby(column, dropna=False).agg(
        Employees=("EmployeeNumber", "nunique"),
        Leavers=("AttritionFlag", "sum"),
    )
    out["AttritionRate"] = out["Leavers"] / out["Employees"]
    if order is not None:
        out = out.reindex(order)
    return out.reset_index()


def format_axis(ax, *, horizontal=False):
    ax.set_facecolor(WHITE)
    for spine in ax.spines.values():
        spine.set_visible(False)
    ax.grid(axis="x" if horizontal else "y", color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(axis="both", labelsize=9, colors=MUTED, length=0)
    if horizontal:
        ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:.0%}"))
    else:
        ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda x, _: f"{x:.0%}"))


def annotate_horizontal(ax, bars, rows):
    for bar, row in zip(bars, rows.itertuples(index=False)):
        value = bar.get_width()
        ax.text(value + 0.006, bar.get_y() + bar.get_height() / 2,
                f"{value:.1%}  ·  {row.Leavers}/{row.Employees}",
                va="center", ha="left", color=INK, fontsize=8.5)


def build_preview(df: pd.DataFrame) -> None:
    overtime = rate_table(df, "OverTime", ["Yes", "No"])
    overtime["OverTime"] = overtime["OverTime"].map({"Yes": "Works overtime", "No": "No overtime"})
    role = rate_table(df, "JobRole").sort_values("AttritionRate", ascending=True)
    satisfaction = rate_table(df, "JobSatisfaction", [1, 2, 3, 4])
    income = df.groupby("Attrition", sort=False)["MonthlyIncome"].agg(["mean", "count"]).reindex(["Yes", "No"])
    df["AgeBand"] = pd.cut(df["Age"], bins=[17, 29, 39, 49, 100], labels=["18–29", "30–39", "40–49", "50+"])
    age = rate_table(df, "AgeBand", ["18–29", "30–39", "40–49", "50+"])
    income_gap = income.loc["No", "mean"] - income.loc["Yes", "mean"]

    fig = plt.figure(figsize=(14, 9), facecolor=PAPER)
    fig.text(0.055, 0.955, "PEOPLE ANALYTICS  /  ATTRITION", fontsize=9, fontweight="bold", color=TEAL, family="DejaVu Sans")
    fig.text(0.055, 0.912, "Where does attrition cluster?", fontsize=24, fontweight="bold", color=INK, family="DejaVu Sans")
    fig.text(0.055, 0.879, "IBM HR Analytics sample  ·  1,470 employees  ·  descriptive comparisons, not causes", fontsize=10, color=MUTED)

    cards = [("ATTRITION RATE", f"{df['AttritionFlag'].mean():.1%}", "237 leavers", RED),
             ("OVERTIME GAP", f"{overtime.iloc[0]['AttritionRate'] - overtime.iloc[1]['AttritionRate']:.1%}", "yes vs no", GOLD),
             ("AVERAGE INCOME GAP", f"{income_gap:,.0f}", "stayers − leavers", TEAL),
             ("HIGHEST ROLE RATE", "39.8%", "Sales Rep · 33/83", RED)]
    for i, (label, value, note, color) in enumerate(cards):
        left = 0.055 + i * 0.23
        rect = plt.Rectangle((left, 0.755), 0.215, 0.09, transform=fig.transFigure,
                             facecolor=WHITE, edgecolor="#E8ECE8", linewidth=0.8, zorder=0)
        fig.add_artist(rect)
        fig.add_artist(plt.Rectangle((left, 0.755), 0.006, 0.09, transform=fig.transFigure,
                                     facecolor=color, edgecolor="none", zorder=1))
        fig.text(left + 0.014, 0.814, label, fontsize=7.3, color=MUTED, fontweight="bold")
        fig.text(left + 0.014, 0.779, value, fontsize=16, color=INK, fontweight="bold")
        fig.text(left + 0.088, 0.78, note, fontsize=7.2, color=MUTED)

    ax1 = fig.add_axes([0.075, 0.475, 0.37, 0.205])
    vals = overtime["AttritionRate"].to_list()
    bars = ax1.barh(overtime["OverTime"], vals, color=[RED, TEAL], height=0.52)
    format_axis(ax1, horizontal=True)
    ax1.set_xlim(0, 0.42)
    ax1.set_title("Overtime marks the clearest split", loc="left", fontsize=12, color=INK, fontweight="bold", pad=12)
    for bar, row in zip(bars, overtime.itertuples(index=False)):
        ax1.text(bar.get_width() + 0.008, bar.get_y() + bar.get_height()/2,
                 f"{bar.get_width():.1%}  ·  {row.Leavers}/{row.Employees}", va="center", color=INK, fontsize=8.5)
    ax1.set_xlabel("Share who left", fontsize=8, color=MUTED, labelpad=6)

    ax2 = fig.add_axes([0.55, 0.445, 0.38, 0.245])
    colors = [RED if name == "Sales Representative" else TEAL for name in role["JobRole"]]
    bars = ax2.barh(role["JobRole"], role["AttritionRate"], color=colors, height=0.57)
    format_axis(ax2, horizontal=True)
    ax2.set_xlim(0, 0.52)
    ax2.set_title("Role differences", loc="left", fontsize=12, color=INK, fontweight="bold", pad=12)
    for bar, row in zip(bars, role.itertuples(index=False)):
        ax2.text(bar.get_width() + 0.008, bar.get_y() + bar.get_height()/2,
                 f"{bar.get_width():.1%}  ·  n={row.Employees}", va="center", color=INK, fontsize=8)

    ax3 = fig.add_axes([0.075, 0.12, 0.37, 0.235])
    bars = ax3.bar(age["AgeBand"].astype(str), age["AttritionRate"],
                   color=[TEAL, "#85AAA2", "#D98964", RED], width=0.58)
    format_axis(ax3)
    ax3.set_ylim(0, 0.3)
    ax3.set_title("Age band", loc="left", fontsize=12, color=INK, fontweight="bold", pad=12)
    ax3.set_xlabel("Age at the time of the record", fontsize=8, color=MUTED, labelpad=6)
    for bar, row in zip(bars, age.itertuples(index=False)):
        ax3.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.008,
                 f"{bar.get_height():.1%}\n{row.Leavers}/{row.Employees}", ha="center", va="bottom", color=INK, fontsize=8)

    ax4 = fig.add_axes([0.55, 0.12, 0.38, 0.235])
    bars = ax4.bar(satisfaction["JobSatisfaction"].astype(str), satisfaction["AttritionRate"],
                   color=[RED, "#D98964", "#85AAA2", TEAL], width=0.58)
    format_axis(ax4)
    ax4.set_ylim(0, 0.3)
    ax4.set_title("Job satisfaction (1–4)", loc="left", fontsize=12, color=INK, fontweight="bold", pad=12)
    ax4.set_xlabel("Rating", fontsize=8, color=MUTED, labelpad=6)
    for bar, row in zip(bars, satisfaction.itertuples(index=False)):
        ax4.text(bar.get_x() + bar.get_width()/2, bar.get_height() + 0.008,
                 f"{bar.get_height():.1%}\n{row.Leavers}/{row.Employees}", ha="center", va="bottom", color=INK, fontsize=8)

    fig.text(0.055, 0.045, "Source: Kaggle IBM HR Analytics Employee Attrition & Performance. Group sizes are shown; comparisons are unadjusted.", fontsize=8, color=MUTED)
    fig.savefig(VISUALS / "dashboard_preview.png", dpi=180, facecolor=PAPER, bbox_inches="tight")
    plt.close(fig)

    summary = []
    for label, tab in [("OverTime", overtime), ("JobRole", role), ("AgeBand", age), ("JobSatisfaction", satisfaction)]:
        for row in tab.to_dict(orient="records"):
            summary.append({"Dimension": label, "Group": str(row[label]), "Employees": int(row["Employees"]),
                            "Leavers": int(row["Leavers"]), "AttritionRate": round(float(row["AttritionRate"]), 6)})
    pd.DataFrame(summary).to_csv(VISUALS / "group_attrition_summary.csv", index=False)


def main() -> None:
    DATA.mkdir(parents=True, exist_ok=True)
    VISUALS.mkdir(parents=True, exist_ok=True)
    if not (DATA / SOURCE.name).exists():
        shutil.copy2(SOURCE, DATA / SOURCE.name)
    df = load_data()
    build_preview(df)
    print(f"Built preview for {len(df):,} rows; overall attrition = {df['AttritionFlag'].mean():.1%}")


if __name__ == "__main__":
    main()
