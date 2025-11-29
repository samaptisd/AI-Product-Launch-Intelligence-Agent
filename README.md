
AI Market / Product Launch Intelligence Agent
=============================================

This project is a small web app that helps product and marketing teams quickly analyse how a company is launching its products and how the market is responding.

It wraps a set of coordinated AI agents (built with agno) behind a clean Flask UI. You can run a deep dive for a single company or a side-by-side comparison for 2–3 companies.

What it does
------------

1. Single-company analysis

Enter a company name or website (for example https://example.com/) and run three different views:

1. Competitor Analysis
   - Looks at how the company positions its product.
   - Highlights launch strengths and weaknesses.
   - Produces a structured launch review with sections like:
     - Market & product positioning
     - Launch strengths (table)
     - Launch weaknesses (table)
     - Strategic takeaways for competitors

2. Market Sentiment
   - Summarises what customers and the broader market are saying.
   - Splits feedback into:
     - Positive sentiment
     - Negative sentiment
     - Overall summary

3. Launch Metrics
   - Focuses on performance signals around the launch:
     - Adoption and engagement signals
     - Press and media attention
     - Market traction highlights
   - Outputs a KPI-style snapshot plus a short implications summary.

Each analysis shows up as a nicely formatted markdown report inside the app.

2. Multi-company comparison

You can also switch to comparison mode and enter 2–3 companies, separated by commas.

Example:

https://www.aludecor.com/, https://www.alstoneindia.com/

The comparison view generates:

- A short high-level summary for the group.
- A comparative overview table (by company).
- Company-by-company notes.
- Strategic recommendations that cut across all companies.
- A simple “Sources” list.

The single-company block is hidden while you are in comparison mode, and you can jump back with one click.

Tech stack
----------

Backend
- Python + Flask
- agno agents and teams
- OpenAIChat model wrapper
- FirecrawlTools for crawling and search

Frontend
- Jinja templates (base.html + the main page template)
- Bootstrap 5
- Custom CSS for status pills, cards and tabs
- app.js for:
  - “Processing… please wait” overlay
  - Turning the clicked button into a red “Loading…” state
  - Toggling between single and multi-company modes

Prerequisites
-------------

- Python 3.10+ installed
- An OpenAI API key
- A Firecrawl API key

Setup
-----

1. Clone or copy the project

   git clone <your-repo-url>
   cd <project-folder>

2. Create and activate a virtual environment

   python -m venv .venv
   # Windows
   .venv\Scripts\activate
   # macOS / Linux
   source .venv/bin/activate

3. Install dependencies

   pip install -r requirements.txt

4. Create a .env file

   In the project root, create a file named .env with:
   
   OPENAI_API_KEY=your-openai-key-here
   FIRECRAWL_API_KEY=your-firecrawl-key-here

   (You can also set these as normal environment variables instead of using .env.)

Running the app
---------------

From the project root (with your virtual environment activated):

Option 1 – using flask command

   export FLASK_APP=app.py      # on Windows use: set FLASK_APP=app.py
   flask run

Option 2 – running the script directly

   python app.py

By default the app will be available at:

   http://127.0.0.1:5000/

How to use
----------

Single company mode

1. Open the app in your browser.
2. In Company Analysis, enter a company website or name.
3. Choose one of the tabs:
   - Competitor Analysis
   - Market Sentiment
   - Launch Metrics
4. Click the corresponding button:
   - “🚀 Analyze Competitor Strategy”
   - “💬 Analyze Market Sentiment”
   - “📊 Analyze Launch Metrics”

While the analysis is running:

- A full-page overlay appears (“Processing… please wait”).
- The button you clicked turns red with a “Loading…” label.
- All submit buttons on that form are disabled to avoid duplicate runs.

When the run finishes, the overlay disappears and the generated report is rendered below the form.

Multi-company comparison mode

1. Click “➕ Add multi-company comparison” in the top-right.
2. The single-company card is hidden and the comparison card is shown.
3. Enter 2–3 companies in the textarea, separated by commas.
4. Click “⚖️ Compare Companies”.

You’ll get:

- A comparison report rendered under the form.
- A quick link at the top to go back to single-company analysis.

Project structure (high level)
------------------------------

The exact layout can vary, but the key pieces are:

- app.py  
  Flask app, route(s), and calls into the agno team for each analysis type.

- templates/
  - base.html – shared layout (Bootstrap, header, etc.)
  - main page template – extends base.html and contains the single/multi-company UI you’re editing.

- static/css/styles.css  
  Styling for cards, tabs, status pills, overlay, and mobile tweaks.

- static/js/app.js  
  Handles the processing overlay, button loading state, and mode toggling.

Customising behaviour
---------------------

Prompts and analysis logic
The prompts sent to the agents (for competitor, sentiment, metrics, and comparison) live in the Python code where product_intelligence_team.run(...) is called. You can tweak wording, add/remove sections, or change how tables are structured there.

Models and settings
The app currently uses OpenAIChat(id="gpt-4o") via agno. If you want to try a different model or tweak settings such as temperature, do it in the agent/team setup.

Styling
Colours, spacing and mobile behaviour are controlled in styles.css. The green “Add multi-company comparison” button and the blue analysis buttons can be tuned there.

Notes and limitations
---------------------

- The quality of the analysis depends heavily on:
  - What Firecrawl can discover for the given company.
  - Publicly available information and content quality.
- The tool is meant to speed up desk research and help you form an opinion. It should not be treated as a source of confidential, proprietary or perfectly complete information.
- Always sanity-check sensitive or high-stakes decisions with your own research.
