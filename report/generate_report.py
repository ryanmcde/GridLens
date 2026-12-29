from pathlib import Path

from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer
)

from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm

from dashboard_data import load_dashboard_data

from reportlab.platypus import Table, TableStyle
from reportlab.lib import colors
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.enums import TA_LEFT

from analysis.statistical_analysis import calculate_multiple_regression
import matplotlib.pyplot as plt
from io import BytesIO

from reportlab.platypus import Image, PageBreak

def create_carbon_intensity_chart(df):

    fig, ax = plt.subplots(figsize=(10, 4))

    ax.plot(
        df["DATE"],
        df["Avg_Actual"],
        linewidth=1.5,
        label="Actual carbon intensity"
    )

    ax.set_title(
        "UK Grid Carbon Intensity",
        fontsize=14,
        fontweight="bold"
    )

    ax.set_ylabel("Carbon intensity (gCO2/kWh)")
    ax.set_xlabel("Date")

    ax.grid(True, alpha=0.3)
    ax.legend()

    fig.autofmt_xdate()
    fig.tight_layout()

    # Save chart to memory rather than creating a separate file
    chart_buffer = BytesIO()

    fig.savefig(
        chart_buffer,
        format="png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)

    chart_buffer.seek(0)

    return chart_buffer
def create_generation_mix_chart(df):

    fig, axes = plt.subplots(
        2, 1,
        figsize=(10, 7),
        sharex=True
    )

    # Renewable share
    axes[0].plot(
        df["DATE"],
        df["RENEWABLE_SHARE"],
        label="Renewable share",
        linewidth=1.5
    )

    axes[0].set_ylabel("Renewable share (%)")
    axes[0].set_title("Renewable Contribution")
    axes[0].grid(True, alpha=0.3)
    axes[0].legend()

    # Gas dependency
    axes[1].plot(
        df["DATE"],
        df["GAS_DEPENDENCY"],
        label="Gas dependency",
        linewidth=1.5
    )

    axes[1].set_ylabel("Gas dependency (%)")
    axes[1].set_xlabel("Date")
    axes[1].set_title("Gas Dependency")
    axes[1].grid(True, alpha=0.3)
    axes[1].legend()

    fig.suptitle(
        "Electricity Generation Mix",
        fontsize=14,
        fontweight="bold"
    )

    fig.autofmt_xdate()
    fig.tight_layout()

    chart_buffer = BytesIO()

    fig.savefig(
        chart_buffer,
        format="png",
        dpi=200,
        bbox_inches="tight"
    )

    plt.close(fig)

    chart_buffer.seek(0)

    return chart_buffer


def main():

    # Load GridLens data
    kpi, full = load_dashboard_data()

    # Calculate headline metrics
    avg_carbon = kpi["Avg_Actual"].mean()
    avg_renewable = kpi["RENEWABLE_SHARE"].mean()
    avg_gas = kpi["GAS_DEPENDENCY"].mean()

    min_carbon = kpi["Avg_Actual"].min()
    max_carbon = kpi["Avg_Actual"].max()

    min_carbon_date = kpi.loc[
        kpi["Avg_Actual"].idxmin(), "DATE"
    ]

    max_carbon_date = kpi.loc[
        kpi["Avg_Actual"].idxmax(), "DATE"
    ]

    # Recalculate regression using the existing analysis function
    model = calculate_multiple_regression(full)

    renewable_coefficient = model.params["RENEWABLE_SHARE"]
    gas_coefficient = model.params["GAS_DEPENDENCY"]
    model_r_squared = model.rsquared

    summer_coefficient = model.params["C(SEASON)[T.Summer]"]
    winter_coefficient = model.params["C(SEASON)[T.Winter]"]

    renewable_pvalue = model.pvalues["RENEWABLE_SHARE"]
    gas_pvalue = model.pvalues["GAS_DEPENDENCY"]
    summer_pvalue = model.pvalues["C(SEASON)[T.Summer]"]
    winter_pvalue = model.pvalues["C(SEASON)[T.Winter]"]


    # Define output location
    BASE_DIR = Path(__file__).resolve().parent.parent
    OUTPUT_DIR = BASE_DIR / "docs"
    OUTPUT_DIR.mkdir(exist_ok=True)

    output_file = OUTPUT_DIR / "GridLens_Analytical_Report.pdf"

    # Create PDF document
    doc = SimpleDocTemplate(
        str(output_file),
        pagesize=A4,
        rightMargin=20 * mm,
        leftMargin=20 * mm,
        topMargin=20 * mm,
        bottomMargin=20 * mm
    )

    # Define styles
    styles = getSampleStyleSheet()

       # Build document content
    story = []

    story.append(
        Paragraph("GridLens", styles["Title"])
    )

    story.append(
        Paragraph(
            "UK Electricity Generation & Carbon Intensity Analysis",
            styles["Heading2"]
        )
    )

    story.append(Spacer(1, 5 * mm))

    story.append(
        Paragraph(
            "EXECUTIVE SUMMARY",
            styles["Heading1"]
        )
    )

    story.append(
        Paragraph(
            f"This report analyses {len(full)} daily observations "
            f"from {kpi['DATE'].min():%d %B %Y} to "
            f"{kpi['DATE'].max():%d %B %Y}, examining the "
            "relationship between UK electricity generation "
            "and grid carbon intensity.",
            styles["BodyText"]
        )
    )

    story.append(Spacer(1, 5 * mm))

    # KPI table
    kpi_table_data = [
        ["Key Performance Indicator", "Result"],
        ["Average carbon intensity", f"{avg_carbon:.2f} gCO2/kWh"],
        ["Mean daily renewable share", f"{avg_renewable:.2f}%"],
        ["Mean daily gas dependency", f"{avg_gas:.2f}%"],
        [
            "Carbon intensity range",
            f"{min_carbon:.2f} – {max_carbon:.2f} gCO2/kWh"
        ]
    ]

    kpi_table = Table(
        kpi_table_data,
        colWidths=[105 * mm, 55 * mm]
    )

    kpi_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#18324B")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ]))

    story.append(kpi_table)

    story.append(Spacer(1, 6 * mm))

    story.append(
        Paragraph("Key Findings", styles["Heading2"])
    )

    story.append(
        Paragraph(
            f"Grid carbon intensity averaged {avg_carbon:.2f} "
            "gCO2/kWh across the reporting period. Daily values "
            f"ranged from {min_carbon:.2f} gCO2/kWh on "
            f"{min_carbon_date:%d %B} to {max_carbon:.2f} "
            f"gCO2/kWh on {max_carbon_date:%d %B}.",
            styles["BodyText"]
        )
    )

    story.append(Spacer(1, 3 * mm))

    story.append(
        Paragraph(
            f"Renewable generation accounted for an average "
            f"{avg_renewable:.2f}% of daily electricity generation, "
            f"while gas dependency averaged {avg_gas:.2f}%. "
            "Both measures varied considerably throughout the "
            "reporting period.",
            styles["BodyText"]
        )
    )

    story.append(Spacer(1, 3 * mm))

    story.append(
        Paragraph(
            f"A multiple regression model produced an R-squared "
            f"value of {model_r_squared:.3f}. Holding the other "
            f"included variables constant, a one percentage-point "
            f"increase in renewable share was associated with a "
            f"{abs(renewable_coefficient):.2f} gCO2/kWh "
            f"{'reduction' if renewable_coefficient < 0 else 'increase'} "
            "in carbon intensity. A one percentage-point increase "
            f"in gas dependency was associated with a "
            f"{abs(gas_coefficient):.2f} gCO2/kWh "
            f"{'increase' if gas_coefficient > 0 else 'reduction'}.",
            styles["BodyText"]
        )
    )

    story.append(Spacer(1, 3 * mm))

    story.append(
        Paragraph(
            "These statistical relationships indicate a strong "
            "association between electricity generation mix and "
            "carbon intensity. They should not be interpreted as "
            "proof of causation.",
            styles["BodyText"]
        )
    )


    story.append(PageBreak())

    story.append(
        Paragraph(
            "Carbon Intensity Trends",
            styles["Heading1"]
        )
    )

    story.append(Spacer(1, 5 * mm))

    carbon_chart = create_carbon_intensity_chart(full)

    story.append(
        Image(
            carbon_chart,
            width=165 * mm,
            height=66 * mm
        )
    )

    story.append(Spacer(1, 5 * mm))

    story.append(
        Paragraph(
            "Daily carbon intensity varied considerably throughout "
            "the reporting period, reflecting changes in the "
            "electricity generation mix and wider system conditions. "
            "The observed range highlights the importance of "
            "understanding when electricity is generated, rather "
            "than relying solely on average carbon intensity.",
            styles["BodyText"]
        )
    )

    story.append(PageBreak())

    story.append(
        Paragraph(
            "Electricity Generation Mix",
            styles["Heading1"]
        )
    )

    story.append(Spacer(1, 5 * mm))

    generation_chart = create_generation_mix_chart(full)

    story.append(
        Image(
            generation_chart,
            width=165 * mm,
            height=115 * mm
        )
    )

    story.append(Spacer(1, 5 * mm))

    story.append(
        Paragraph(
            "Renewable share and gas dependency varied substantially "
            "throughout the reporting period. These movements provide "
            "important context for interpreting changes in grid "
            "carbon intensity. Periods of higher renewable contribution "
            "generally coincide with lower carbon intensity, while "
            "greater gas dependency is associated with higher "
            "carbon intensity.",
            styles["BodyText"]
        )
    )

    story.append(PageBreak())

    story.append(Paragraph(
        "Statistical Analysis & Key Drivers",
        styles["Heading1"]
    ))

    story.append(Spacer(1, 8))

    story.append(Paragraph(
        "Multiple Regression Results",
        styles["Heading2"]
    ))

    regression_data = [
        ["Variable", "Coefficient", "P-value"],
        [
            "Renewable share",
            f"{renewable_coefficient:.3f}",
            f"{renewable_pvalue:.3f}"
        ],
        [
            "Gas dependency",
            f"{gas_coefficient:.3f}",
            f"{gas_pvalue:.3f}"
        ],
        [
            "Summer vs Spring",
            f"{summer_coefficient:.3f}",
            f"{summer_pvalue:.3f}"
        ],
        [
            "Winter vs Spring",
            f"{winter_coefficient:.3f}",
            f"{winter_pvalue:.3f}"
        ]
    ]

    regression_table = Table(
        regression_data,
        colWidths=[65 * mm, 45 * mm, 35 * mm]
    )

    regression_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#263B50")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.lightgrey),
        ("ALIGN", (1, 1), (-1, -1), "CENTER"),
        ("PADDING", (0, 0), (-1, -1), 7),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1),
        [colors.white, colors.HexColor("#F1F4F7")])
    ]))

    story.append(regression_table)
    story.append(Spacer(1, 10))


    story.append(Paragraph(
        "Key Findings",
        styles["Heading2"]
    ))

    story.append(Paragraph(
        "<b>Renewable generation:</b> A one percentage-point increase "
        "in renewable share is associated with an estimated reduction "
        "of approximately 1.02 gCO2/kWh in average carbon intensity, "
        "holding the other model variables constant. This relationship "
        "is statistically significant.",
        styles["BodyText"]
    ))

    story.append(Spacer(1, 8))

    story.append(Paragraph(
        "<b>Gas dependency:</b> A one percentage-point increase in "
        "gas dependency is associated with an estimated increase "
        "of approximately 2.93 gCO2/kWh in average carbon intensity, "
        "holding the other model variables constant. This relationship "
        "is also statistically significant.",
        styles["BodyText"]
    ))

    story.append(Spacer(1, 8))

    story.append(Paragraph(
        "<b>Seasonal effects:</b> Summer carbon intensity was "
        "approximately 4.79 gCO2/kWh higher than Spring, after "
        "accounting for renewable share and gas dependency. The "
        "difference was statistically significant. Winter was not "
        "significantly different from Spring.",
        styles["BodyText"]
    ))

    story.append(Spacer(1, 8))

    story.append(Paragraph(
        "<b>Model performance:</b> The regression achieved an "
        "R-squared of approximately 0.994, indicating that the "
        "included variables explain a large proportion of the "
        "observed variation in daily carbon intensity within this "
        "dataset.",
        styles["BodyText"]
    ))

    story.append(Spacer(1, 12))

    story.append(Paragraph(
        "Model Limitations & Considerations",
        styles["Heading2"]
    ))

    story.append(Paragraph(
        "<b>Correlation versus causation:</b> The regression identifies "
        "statistical associations between generation mix and carbon "
        "intensity. These relationships should not be interpreted as "
        "proof of direct causation.",
        styles["BodyText"]
    ))

    story.append(Spacer(1, 6))

    story.append(Paragraph(
        "<b>Related explanatory variables:</b> Renewable share and gas "
        "dependency are both measures of the electricity generation "
        "mix. Their relationship means individual coefficients should "
        "be interpreted with care, as changes in one may coincide "
        "with changes in other generation sources.",
        styles["BodyText"]
    ))

    story.append(Spacer(1, 6))

    story.append(Paragraph(
        "<b>Time period:</b> The analysis covers January to June 2026. "
        "It therefore captures only part of the annual cycle and does "
        "not include autumn conditions. Findings should not "
        "automatically be generalised to a full year.",
        styles["BodyText"]
    ))

    story.append(Spacer(1, 6))

    story.append(Paragraph(
        "<b>Residual autocorrelation:</b> The Durbin-Watson statistic "
        "of approximately 1.16 indicates remaining positive "
        "autocorrelation in the model residuals. HAC robust standard "
        "errors were used to improve statistical inference, although "
        "this does not remove the underlying autocorrelation.",
        styles["BodyText"]
    ))

    story.append(PageBreak())

    story.append(Paragraph(
        "Commercial Implications & Recommendations",
        styles["Heading1"]
    ))

    story.append(Spacer(1, 10))


    story.append(Paragraph(
        "Commercial Recommendations",
        styles["Heading2"]
    ))

    story.append(Spacer(1, 8))

    story.append(Paragraph(
        "<b>1. Optimise renewable energy exposure</b><br/>"
        "Energy procurement strategies should consider the changing "
        "availability of renewable generation. Businesses with flexible "
        "electricity demand may be able to align consumption with "
        "periods of higher renewable contribution and lower grid "
        "carbon intensity.",
        styles["BodyText"]
    ))

    story.append(Spacer(1, 12))

    story.append(Paragraph(
        "<b>2. Monitor gas dependency</b><br/>"
        "Gas dependency provides a useful indicator of the generation "
        "mix and its relationship with carbon intensity. Monitoring "
        "this alongside wholesale electricity prices and market "
        "conditions could help businesses better understand periods "
        "of potential carbon and cost exposure.",
        styles["BodyText"]
    ))

    story.append(Spacer(1, 12))

    story.append(Paragraph(
        "<b>3. Identify opportunities for operational flexibility</b><br/>"
        "Businesses with controllable electricity demand should "
        "investigate opportunities to shift consumption towards "
        "periods of lower carbon intensity. This could support "
        "decarbonisation objectives while potentially creating "
        "commercial value where flexible tariffs or market incentives "
        "are available.",
        styles["BodyText"]
    ))

    story.append(Spacer(1, 20))

    story.append(Paragraph(
        "Conclusion",
        styles["Heading2"]
    ))

    story.append(Spacer(1, 8))

    story.append(Paragraph(
        "The analysis demonstrates a clear statistical relationship "
        "between the UK electricity generation mix and daily carbon "
        "intensity. Higher renewable contribution is associated with "
        "lower carbon intensity, while greater gas dependency is "
        "associated with higher carbon intensity. These findings "
        "highlight the importance of monitoring generation conditions "
        "when developing procurement, decarbonisation and operational "
        "flexibility strategies.",
        styles["BodyText"]
    ))

    story.append(Spacer(1, 8))

    story.append(Paragraph(
        "GridLens provides a foundation for turning electricity "
        "system data into practical analytical insights. Further "
        "development could incorporate wholesale electricity prices, "
        "demand forecasts and more extensive historical data to "
        "support deeper commercial decision-making.",
        styles["BodyText"]
    ))


    def add_page_number(canvas, doc):
        canvas.saveState()
        canvas.setTitle(
            "GridLens - UK Electricity Generation & Carbon Intensity Analysis"
        )

        canvas.setAuthor("GridLens")
        canvas.setSubject(
            "UK electricity generation, renewable contribution "
            "and carbon intensity analysis"
        )

        canvas.setCreator("GridLens Analytical Reporting Pipeline")
        
        # Header
        canvas.setFont("Helvetica-Bold", 9)
        canvas.setFillColor(colors.HexColor("#263B50"))
        canvas.drawString(
            20 * mm,
            A4[1] - 12 * mm,
            "GridLens"
        )

        canvas.setStrokeColor(colors.HexColor("#D9E0E6"))
        canvas.setLineWidth(0.5)
        canvas.line(
            20 * mm,
            A4[1] - 15 * mm,
            A4[0] - 20 * mm,
            A4[1] - 15 * mm
        )

        # Footer
        canvas.setFont("Helvetica", 8)
        canvas.setFillColor(colors.grey)
        canvas.drawString(
            20 * mm,
            12 * mm,
            "UK Electricity Generation & Carbon Intensity Analysis"
        )

        canvas.drawRightString(
            A4[0] - 20 * mm,
            12 * mm,
            f"Page {doc.page}"
        )

        canvas.restoreState()


    doc.build(
        story,
        onFirstPage=add_page_number,
        onLaterPages=add_page_number
    )


if __name__ == "__main__":
    main()