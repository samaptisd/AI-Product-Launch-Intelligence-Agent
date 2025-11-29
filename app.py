import os
from textwrap import dedent

from dotenv import load_dotenv
from flask import (
    Flask,
    render_template,
    request,
    redirect,
    url_for,
    flash,
)
import markdown

from agno.agent import Agent
from agno.run.agent import RunOutput
from agno.team import Team
from agno.models.openai import OpenAIChat
from agno.tools.firecrawl import FirecrawlTools

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
FIRECRAWL_API_KEY = os.getenv("FIRECRAWL_API_KEY")

if OPENAI_API_KEY:
    os.environ["OPENAI_API_KEY"] = OPENAI_API_KEY
if FIRECRAWL_API_KEY:
    os.environ["FIRECRAWL_API_KEY"] = FIRECRAWL_API_KEY

app = Flask(__name__)
app.secret_key = os.getenv("FLASK_SECRET_KEY", "dev-secret-key")

product_intelligence_team: Team | None = None


def create_team() -> Team | None:
    """Create and cache the Product Intelligence Team."""
    global product_intelligence_team

    if product_intelligence_team is not None:
        return product_intelligence_team

    if not (OPENAI_API_KEY and FIRECRAWL_API_KEY):
        return None

    firecrawl_tools = FirecrawlTools(api_key=FIRECRAWL_API_KEY)

    launch_analyst = Agent(
        name="Product Launch Analyst",
        description=dedent(
            """
            You are a senior Go-To-Market strategist who evaluates competitor product launches with a critical, evidence-driven lens.
            Your objective is to uncover:
            • How the product is positioned in the market
            • Which launch tactics drove success (strengths)
            • Where execution fell short (weaknesses)
            • Actionable learnings competitors can leverage
            Always cite observable signals (messaging, pricing actions, channel mix, timing, engagement metrics). Maintain a crisp, executive tone and focus on strategic value.
            IMPORTANT: Conclude your report with a 'Sources:' section, listing all URLs of websites you crawled or searched for this analysis.
            """
        ),
        model=OpenAIChat(id="gpt-4o"),
        tools=[firecrawl_tools],
        debug_mode=True,
        markdown=True,
        exponential_backoff=True,
        delay_between_retries=2,
    )

    sentiment_analyst = Agent(
        name="Market Sentiment Specialist",
        description=dedent(
            """
            You are a market research expert specializing in sentiment analysis and consumer perception tracking.
            Your expertise includes:
            • Analyzing social media sentiment and customer feedback
            • Identifying positive and negative sentiment drivers
            • Tracking brand perception trends across platforms
            • Monitoring customer satisfaction and review patterns
            • Providing actionable insights on market reception
            Focus on extracting sentiment signals from social platforms, review sites, forums, and customer feedback channels.
            IMPORTANT: Conclude your report with a 'Sources:' section, listing all URLs of websites you crawled or searched for this analysis.
            """
        ),
        model=OpenAIChat(id="gpt-4o"),
        tools=[firecrawl_tools],
        debug_mode=True,
        markdown=True,
        exponential_backoff=True,
        delay_between_retries=2,
    )

    metrics_analyst = Agent(
        name="Launch Metrics Specialist",
        description=dedent(
            """
            You are a product launch performance analyst who specializes in tracking and analyzing launch KPIs.
            Your focus areas include:
            • User adoption and engagement metrics
            • Revenue and business performance indicators
            • Market penetration and growth rates
            • Press coverage and media attention analysis
            • Social media traction and viral coefficient tracking
            • Competitive market share analysis
            Always provide quantitative insights with context and benchmark against industry standards when possible.
            IMPORTANT: Conclude your report with a 'Sources:' section, listing all URLs of websites you crawled or searched for this analysis.
            """
        ),
        model=OpenAIChat(id="gpt-4o"),
        tools=[firecrawl_tools],
        debug_mode=True,
        markdown=True,
        exponential_backoff=True,
        delay_between_retries=2,
    )

    product_intelligence_team = Team(
        name="Product Intelligence Team",
        model=OpenAIChat(id="gpt-4o"),
        members=[launch_analyst, sentiment_analyst, metrics_analyst],
        instructions=[
            "Coordinate the analysis based on the user's request type:",
            "1. For competitor analysis: Use the Product Launch Analyst to evaluate positioning, strengths, weaknesses, and strategic insights",
            "2. For market sentiment: Use the Market Sentiment Specialist to analyze social media sentiment, customer feedback, and brand perception",
            "3. For launch metrics: Use the Launch Metrics Specialist to track KPIs, adoption rates, press coverage, and performance indicators",
            "Always provide evidence-based insights with specific examples and data points",
            "Structure responses with clear sections and actionable recommendations",
            "Include sources section with all URLs crawled or searched",
        ],
        markdown=True,
        debug_mode=True,
        show_members_responses=True,
    )

    return product_intelligence_team


def expand_competitor_report(bullet_text: str, competitor: str) -> str:
    team = create_team()
    if not team:
        raise RuntimeError("Product intelligence team not initialized (missing API keys).")

    prompt = (
        f"Transform the insight bullets below into a professional launch review for product managers analysing {competitor}.\n\n"
        f"Produce well-structured **Markdown** with a mix of tables, call-outs and concise bullet points — avoid long paragraphs.\n\n"
        f"=== FORMAT SPECIFICATION ===\n"
        f"# {competitor} – Launch Review\n\n"
        f"## 1. Market & Product Positioning\n"
        f"• Bullet point summary of how the product is positioned (max 6 bullets).\n\n"
        f"## 2. Launch Strengths\n"
        f"| Strength | Evidence / Rationale |\n|---|---|\n| … | … | (add 4-6 rows)\n\n"
        f"## 3. Launch Weaknesses\n"
        f"| Weakness | Evidence / Rationale |\n|---|---|\n| … | … | (add 4-6 rows)\n\n"
        f"## 4. Strategic Takeaways for Competitors\n"
        f"1. … (max 5 numbered recommendations)\n\n"
        f"=== SOURCE BULLETS ===\n{bullet_text}\n\n"
        f"Guidelines:\n"
        f"• Populate the tables with specific points derived from the bullets.\n"
        f"• Only include rows that contain meaningful data; omit any blank entries."
    )
    resp: RunOutput = team.run(prompt)
    return resp.content if hasattr(resp, "content") else str(resp)


def expand_sentiment_report(bullet_text: str, product: str) -> str:
    team = create_team()
    if not team:
        raise RuntimeError("Product intelligence team not initialized (missing API keys).")

    prompt = (
        f"Use the tagged bullets below to create a concise market-sentiment brief for **{product}**.\n\n"
        f"### Positive Sentiment\n"
        f"• List each positive point as a separate bullet (max 6).\n\n"
        f"### Negative Sentiment\n"
        f"• List each negative point as a separate bullet (max 6).\n\n"
        f"### Overall Summary\n"
        f"Provide a short paragraph (≤120 words) summarising the overall sentiment balance and key drivers.\n\n"
        f"Tagged Bullets:\n{bullet_text}"
    )
    resp: RunOutput = team.run(prompt)
    return resp.content if hasattr(resp, "content") else str(resp)


def expand_metrics_report(bullet_text: str, launch: str) -> str:
    team = create_team()
    if not team:
        raise RuntimeError("Product intelligence team not initialized (missing API keys).")

    prompt = (
        f"Convert the KPI bullets below into a launch-performance snapshot for **{launch}** suitable for an executive dashboard.\n\n"
        f"## Key Performance Indicators\n"
        f"| Metric | Value / Detail | Source |\n"
        f"|---|---|---|\n"
        f"| … | … | … |  (include one row per KPI)\n\n"
        f"## Qualitative Signals\n"
        f"• Bullet list of notable qualitative insights (max 5).\n\n"
        f"## Summary & Implications\n"
        f"Brief paragraph (≤120 words) highlighting what the metrics imply about launch success and next steps.\n\n"
        f"KPI Bullets:\n{bullet_text}"
    )
    resp: RunOutput = team.run(prompt)
    return resp.content if hasattr(resp, "content") else str(resp)


@app.route("/", methods=["GET", "POST"])
def index():
    team = create_team()
    team_ready = team is not None

    report_html = None           
    comparison_html = None       
    analysis_type = None
    company_name = ""
    companies_input = ""          

    if request.method == "POST":
        form_type = request.form.get("form_type", "single")

        if form_type == "single":
            company_name = (request.form.get("company_name") or "").strip()
            analysis_type = (request.form.get("analysis_type") or "competitor").strip().lower()

            if not company_name:
                flash("Please enter a company name.", "error")
                return redirect(url_for("index"))

            if not team_ready:
                flash("API keys missing. Set OPENAI_API_KEY and FIRECRAWL_API_KEY in .env.", "error")
                return redirect(url_for("index"))

            try:
                if analysis_type == "competitor":
                    bullets: RunOutput = team.run(
                        f"Generate up to 16 evidence-based insight bullets about {company_name}'s most recent product launches.\n"
                        f"Format requirements:\n"
                        f"• Start every bullet with exactly one tag: Positioning | Strength | Weakness | Learning\n"
                        f"• Follow the tag with a concise statement (max 30 words) referencing concrete observations: messaging, differentiation, pricing, channel selection, timing, engagement metrics, or customer feedback."
                    )
                    long_text_md = expand_competitor_report(
                        bullets.content if hasattr(bullets, "content") else str(bullets),
                        company_name,
                    )

                elif analysis_type == "sentiment":
                    bullets: RunOutput = team.run(
                        f"Summarize market sentiment for {company_name} in <=10 bullets. "
                        f"Cover top positive & negative themes with source mentions (G2, Reddit, Twitter, customer reviews)."
                    )
                    long_text_md = expand_sentiment_report(
                        bullets.content if hasattr(bullets, "content") else str(bullets),
                        company_name,
                    )

                elif analysis_type == "metrics":
                    bullets: RunOutput = team.run(
                        f"List (max 10 bullets) the most important publicly available KPIs & qualitative signals for {company_name}'s recent product launches. "
                        f"Include engagement stats, press coverage, adoption metrics, and market traction data if available."
                    )
                    long_text_md = expand_metrics_report(
                        bullets.content if hasattr(bullets, "content") else str(bullets),
                        company_name,
                    )
                else:
                    flash("Unknown analysis type.", "error")
                    return redirect(url_for("index"))

                report_html = markdown.markdown(
                    long_text_md, extensions=["tables", "fenced_code"]
                )

            except Exception as e:
                flash(f"Error while running analysis: {e}", "error")

        elif form_type == "compare":
            companies_input = (request.form.get("companies") or "").strip()
            company_list = [c.strip() for c in companies_input.split(",") if c.strip()]

            if len(company_list) < 2 or len(company_list) > 3:
                flash("Please enter 2 or 3 companies separated by commas.", "error")
                return redirect(url_for("index"))

            if not team_ready:
                flash("API keys missing. Set OPENAI_API_KEY and FIRECRAWL_API_KEY in .env.", "error")
                return redirect(url_for("index"))

            try:
                companies_str = ", ".join(company_list)
                comparison_prompt = f"""
You are the coordinated Product Intelligence Team (Product Launch Analyst, Market Sentiment Specialist, Launch Metrics Specialist).

Compare the most recent product launches of the following companies:
{companies_str}

Produce a **Markdown** report structured as:

# Multi-company Product Launch Comparison – {companies_str}

## 1. High-level Summary
Short paragraph (≤150 words) summarising how these companies differ in launch strategy, market positioning, sentiment, and performance.

## 2. Comparative Overview Table
| Company | Launch positioning | Market sentiment snapshot | Launch KPI highlight | Notable strengths | Key risks / weaknesses |
|---|---|---|---|---|---|
| … | … | … | … | … | … |

## 3. Company-by-Company Notes
### {company_list[0]}
- 3–5 bullets on launch strategy, sentiment and KPIs

### {company_list[1]}
- 3–5 bullets on launch strategy, sentiment and KPIs

{"### " + company_list[2] + "\n- 3–5 bullets on launch strategy, sentiment and KPIs" if len(company_list) == 3 else ""}

## 4. Strategic Recommendations
- 3–6 cross-company recommendations highlighting:
  - What each company can learn from the others
  - Where competitors can differentiate in their own launches

IMPORTANT:
- Be specific and evidence-driven wherever possible (e.g., mention channels, messaging angles, rough traction signals if publicly visible).
- End with a 'Sources:' section listing all URLs you used.
"""
                resp: RunOutput = team.run(comparison_prompt)
                comparison_md = resp.content if hasattr(resp, "content") else str(resp)
                comparison_html = markdown.markdown(
                    comparison_md, extensions=["tables", "fenced_code"]
                )

            except Exception as e:
                flash(f"Error while running multi-company comparison: {e}", "error")

    return render_template(
        "index.html",
        team_ready=team_ready,
        company_name=company_name,
        analysis_type=analysis_type,
        report_html=report_html,
        comparison_html=comparison_html,
        companies_input=companies_input,
    )


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True, use_reloader=False)
