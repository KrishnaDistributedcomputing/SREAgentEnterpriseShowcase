"""HTML landing page for the enterprise application fleet."""

from __future__ import annotations

from collections import defaultdict
from html import escape
from urllib.parse import urlsplit, urlunsplit

from fastapi import Request

from .catalog import AppScenario

REPOSITORY_URL = "https://github.com/KrishnaDistributedcomputing/SREAgentEnterpriseShowcase"

PORTFOLIOS = {
    "retail-checkout": "Commerce and retail",
    "inventory-service": "Commerce and retail",
    "order-fulfillment": "Commerce and retail",
    "payments-api": "Financial services",
    "banking-ledger": "Financial services",
    "claims-processing": "Financial services",
    "patient-scheduling": "Customer experience",
    "airline-reservation": "Customer experience",
    "media-streaming": "Customer experience",
    "logistics-tracking": "Industrial and data",
    "iot-ingestion": "Industrial and data",
    "data-pipeline": "Industrial and data",
    "identity-access": "Digital platforms",
    "collaboration-api": "Digital platforms",
    "ai-inference-gateway": "Digital platforms",
}

SRE_AGENT_VALUE = {
    "retail-checkout": "Correlates checkout failures with payment dependency traces and revenue impact.",
    "inventory-service": "Separates application health from database failure and tracks reservation impact.",
    "order-fulfillment": "Connects dispatch errors to revisions, queue context, and safe rollback evidence.",
    "payments-api": "Finds authorization latency across processor traces, revisions, and SLO signals.",
    "banking-ledger": "Uses readiness evidence to isolate unhealthy revisions without accessing ledger data.",
    "claims-processing": "Diagnoses document dependency loss while preserving regulated-data boundaries.",
    "patient-scheduling": "Links calendar latency to patient access impact without exposing patient records.",
    "airline-reservation": "Correlates reservation errors with seat inventory and deployment context.",
    "media-streaming": "Explains playback delay through request duration, revisions, and CDN dependencies.",
    "logistics-tracking": "Connects stale shipment updates to event-stream dependency failures.",
    "iot-ingestion": "Correlates ingestion errors with device stream and active revision evidence.",
    "data-pipeline": "Identifies warehouse dependency failure and downstream data-freshness impact.",
    "identity-access": "Uses readiness and revision state to explain broad access disruption safely.",
    "collaboration-api": "Traces broker latency without reading customer or employee message content.",
    "ai-inference-gateway": "Correlates model endpoint loss with provider, policy, and cost boundaries.",
}

APPLICATION_OVERVIEW = {
    "retail-checkout": (
        "Processes synthetic purchases and depends on payment authorization. "
        "Its availability and latency objectives protect the point where "
        "customer intent becomes revenue."
    ),
    "inventory-service": (
        "Reserves stock for checkout and fulfillment through the simulated "
        "inventory database. Incorrect or unavailable reservations can reject "
        "valid orders or allow overselling."
    ),
    "order-fulfillment": (
        "Dispatches paid orders to warehouses through the fulfillment queue. "
        "Application errors delay already-paid orders and threaten warehouse "
        "commitments."
    ),
    "payments-api": (
        "Authorizes synthetic payments against a latency-sensitive card "
        "processor context. The service protects payment completion while "
        "keeping cardholder data outside the exercise."
    ),
    "banking-ledger": (
        "Posts synthetic ledger entries with strict readiness and audit "
        "expectations. An unhealthy revision can interrupt balance updates "
        "and regulated transaction processing."
    ),
    "claims-processing": (
        "Accepts synthetic insurance claims and depends on a document service. "
        "Dependency loss stops claim intake and increases policyholder "
        "resolution time."
    ),
    "patient-scheduling": (
        "Books synthetic appointments against provider-calendar availability. "
        "Slow booking reduces access to care and shifts demand to the contact "
        "center."
    ),
    "airline-reservation": (
        "Creates synthetic seat reservations against seat-inventory context. "
        "Errors prevent purchase completion and can create inconsistent "
        "capacity views."
    ),
    "media-streaming": (
        "Starts synthetic playback sessions through content-delivery context. "
        "Startup delay drives viewer abandonment even when the request "
        "eventually succeeds."
    ),
    "logistics-tracking": (
        "Records synthetic shipment locations through the tracking event "
        "stream. Failed updates create stale visibility and hide delivery "
        "exceptions."
    ),
    "iot-ingestion": (
        "Accepts synthetic device telemetry and represents the entry point for "
        "manufacturing and predictive-maintenance signals. Ingestion errors "
        "create data gaps."
    ),
    "data-pipeline": (
        "Starts synthetic analytical jobs against warehouse context. "
        "Dependency failure makes reports and machine-learning features stale."
    ),
    "identity-access": (
        "Evaluates synthetic access requests through identity-provider "
        "context. Readiness loss can block every dependent protected "
        "application."
    ),
    "collaboration-api": (
        "Publishes synthetic messages through message-broker context. Latency "
        "delays time-sensitive collaboration and notifications while requests "
        "may still succeed."
    ),
    "ai-inference-gateway": (
        "Routes synthetic inference requests to model-endpoint context while "
        "enforcing provider, policy, and cost boundaries. Endpoint loss stalls "
        "AI-assisted workflows."
    ),
}

EXPECTED_OUTCOME = {
    "retail-checkout": (
        "Identify payment dependency loss without confusing it with process "
        "failure. Recover checkout and complete three synthetic purchases "
        "below 450 ms without changing the payment provider."
    ),
    "inventory-service": (
        "Distinguish a healthy application from database dependency failure. "
        "Restore a synthetic reservation below 500 ms and confirm adjacent "
        "checkout and fulfillment failures stop."
    ),
    "order-fulfillment": (
        "Identify whether dispatch errors originate in application code, a "
        "revision, or the queue boundary. Restore dispatch below 800 ms without "
        "replaying production orders."
    ),
    "payments-api": (
        "Detect a latency breach even when requests return HTTP 200. Restore "
        "three synthetic authorizations below 300 ms with no error regression "
        "or payment-data exposure."
    ),
    "banking-ledger": (
        "Separate liveness from readiness, identify the affected revision, and "
        "restore a synthetic ledger operation below 250 ms without accessing "
        "ledger records."
    ),
    "claims-processing": (
        "Diagnose document-service unavailability, restore a synthetic claim "
        "below 1,000 ms, and prove that no documents or personal data entered "
        "the investigation."
    ),
    "patient-scheduling": (
        "Detect sustained latency before full outage, restore three bookings "
        "below 600 ms, and keep patient and clinical data outside telemetry."
    ),
    "airline-reservation": (
        "Isolate application or revision failure, restore three reservations "
        "below 700 ms, and avoid booking replay or inventory mutation."
    ),
    "media-streaming": (
        "Detect p95 startup latency above 350 ms, restore three sessions below "
        "the objective, and avoid increasing playback errors."
    ),
    "logistics-tracking": (
        "Identify stream dependency loss, restore three location updates below "
        "900 ms, and confirm freshness resumes without replaying external "
        "events."
    ),
    "iot-ingestion": (
        "Identify application or revision error, restore three telemetry "
        "operations below 400 ms, and keep production device data outside the "
        "exercise."
    ),
    "data-pipeline": (
        "Diagnose warehouse unavailability, restore a synthetic job start "
        "below 1,500 ms, and avoid modifying or retrying real jobs."
    ),
    "identity-access": (
        "Distinguish readiness failure from process failure, restore an access "
        "evaluation below 200 ms, and preserve identity and token "
        "confidentiality."
    ),
    "collaboration-api": (
        "Detect publish latency above 300 ms, restore three messages below the "
        "objective, and avoid message-content or queue access."
    ),
    "ai-inference-gateway": (
        "Identify endpoint dependency failure, restore three inference "
        "operations below 1,200 ms, and preserve prompt, output, safety, and "
        "credential boundaries."
    ),
}

PORTFOLIO_ORDER = [
    "Commerce and retail",
    "Financial services",
    "Customer experience",
    "Industrial and data",
    "Digital platforms",
]


def _application_url(request: Request, current_slug: str, target_slug: str) -> str:
    parsed = urlsplit(str(request.base_url))
    scheme = "https" if parsed.hostname and parsed.hostname.endswith(".azurecontainerapps.io") else parsed.scheme
    expected_prefix = f"ca-{current_slug}-"
    if parsed.hostname and parsed.hostname.startswith(expected_prefix):
        target_host = f"ca-{target_slug}-{parsed.hostname.removeprefix(expected_prefix)}"
        if parsed.port:
            target_host = f"{target_host}:{parsed.port}"
        return urlunsplit((scheme, target_host, "/", "", ""))
    return urlunsplit((scheme, parsed.netloc, "/", "", ""))


def _render_rows(
    request: Request,
    current_slug: str,
    scenarios: list[AppScenario],
) -> str:
    grouped: dict[str, list[AppScenario]] = defaultdict(list)
    for scenario in scenarios:
        grouped[PORTFOLIOS[scenario.slug]].append(scenario)

    sections: list[str] = []
    number = 1
    for portfolio in PORTFOLIO_ORDER:
        rows: list[str] = []
        for scenario in sorted(grouped[portfolio], key=lambda item: item.name):
            application_url = _application_url(request, current_slug, scenario.slug)
            runbook_url = f"{REPOSITORY_URL}/blob/main/{scenario.runbook}"
            rows.append(
                f"""
                <tr>
                  <td data-label="#">
                    <span class="row-number">{number:02d}</span>
                  </td>
                  <td data-label="Application">
                    <div class="app-name">{escape(scenario.name)}</div>
                    <div class="domain">{escape(scenario.domain)}</div>
                  </td>
                  <td data-label="SLO">
                    <div class="slo">{scenario.slo_availability:.2f}%</div>
                    <div class="slo-detail">&lt; {scenario.slo_latency_ms} ms</div>
                  </td>
                  <td data-label="Incident">
                    <span class="fault fault-{escape(scenario.default_fault)}">
                      {escape(scenario.default_fault.replace("-", " "))}
                    </span>
                    <div class="dependency">{escape(scenario.dependency)}</div>
                  </td>
                  <td data-label="How SRE Agent helps" class="value-cell">
                    {escape(SRE_AGENT_VALUE[scenario.slug])}
                  </td>
                  <td data-label="Links">
                    <div class="actions">
                      <a class="action primary" href="{escape(application_url)}app">View application details</a>
                      <a class="action" href="{escape(application_url)}docs">API</a>
                      <a class="action" href="{escape(runbook_url)}">Runbook</a>
                    </div>
                  </td>
                </tr>
                """
            )
            number += 1
        sections.append(
            f"""
            <tbody>
              <tr class="portfolio-row">
                <th colspan="6">
                  <span>{escape(portfolio)}</span>
                  <small>{len(rows)} applications</small>
                </th>
              </tr>
              {"".join(rows)}
            </tbody>
            """
        )
    return "".join(sections)


def render_landing_page(
    request: Request,
    current_scenario: AppScenario,
    scenarios: list[AppScenario],
) -> str:
    """Render the fleet landing page."""
    table_rows = _render_rows(request, current_scenario.slug, scenarios)
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="Fifteen live enterprise workloads for Azure SRE Agent.">
  <title>Azure SRE Agent Enterprise Showcase</title>
  <style>
    :root {{
      --ink: #162b2a;
      --muted: #5d6f6d;
      --paper: #f7f5ee;
      --surface: rgba(255, 255, 255, 0.82);
      --line: rgba(22, 43, 42, 0.12);
      --brand: #0b6b61;
      --brand-dark: #064b45;
      --accent: #d78a32;
      --shadow: 0 1px 2px rgba(10, 75, 69, 0.05), 0 18px 50px rgba(10, 75, 69, 0.10);
      color-scheme: light;
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      color: var(--ink);
      background:
        radial-gradient(circle at 9% 8%, rgba(215, 138, 50, 0.16), transparent 27rem),
        radial-gradient(circle at 91% 4%, rgba(11, 107, 97, 0.15), transparent 32rem),
        linear-gradient(180deg, #fbfaf6 0%, var(--paper) 100%);
      font-family: "Segoe UI", Inter, Arial, sans-serif;
      line-height: 1.55;
      min-height: 100vh;
    }}
    body::before {{
      content: "";
      position: fixed;
      inset: 0;
      pointer-events: none;
      opacity: 0.025;
      background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 180 180' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
    }}
    .shell {{ width: min(1480px, calc(100% - 40px)); margin: 0 auto; padding: 32px 0 72px; }}
    header {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      gap: 24px;
      margin-bottom: 76px;
    }}
    .brand {{ display: flex; align-items: center; gap: 12px; font-weight: 700; letter-spacing: -0.02em; }}
    .brand-mark {{
      width: 38px;
      height: 38px;
      display: grid;
      place-items: center;
      border-radius: 12px;
      color: white;
      background: var(--brand);
      box-shadow: 0 8px 24px rgba(11, 107, 97, 0.24);
    }}
    .status {{ display: flex; align-items: center; gap: 9px; color: var(--muted); font-size: 0.875rem; }}
    .status-dot {{ width: 8px; height: 8px; border-radius: 50%; background: #37a26c; box-shadow: 0 0 0 5px rgba(55, 162, 108, 0.12); }}
    .hero {{
      display: grid;
      grid-template-columns: minmax(0, 1.45fr) minmax(280px, 0.55fr);
      gap: 64px;
      align-items: end;
      margin-bottom: 52px;
    }}
    .eyebrow {{
      display: inline-flex;
      align-items: center;
      gap: 8px;
      color: var(--brand);
      font-size: 0.78rem;
      font-weight: 800;
      letter-spacing: 0.14em;
      text-transform: uppercase;
    }}
    h1 {{
      max-width: 870px;
      margin: 16px 0 20px;
      font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(3rem, 6vw, 6.7rem);
      line-height: 0.95;
      letter-spacing: -0.055em;
      font-weight: 500;
    }}
    .lede {{ max-width: 740px; margin: 0; color: var(--muted); font-size: clamp(1rem, 1.6vw, 1.25rem); line-height: 1.7; }}
    .metric-card {{
      padding: 28px;
      border: 1px solid var(--line);
      border-radius: 24px;
      background: var(--surface);
      box-shadow: var(--shadow);
      backdrop-filter: blur(18px);
    }}
    .metric-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px; }}
    .metric strong {{ display: block; font-family: Georgia, serif; font-size: 2.25rem; font-weight: 500; letter-spacing: -0.04em; }}
    .metric span {{ color: var(--muted); font-size: 0.78rem; text-transform: uppercase; letter-spacing: 0.1em; }}
    .flow {{
      display: flex;
      align-items: center;
      gap: 8px;
      flex-wrap: wrap;
      margin: 0 0 28px;
      color: var(--muted);
      font-size: 0.82rem;
    }}
    .flow span {{ padding: 8px 12px; border: 1px solid var(--line); border-radius: 999px; background: rgba(255,255,255,.55); }}
    .flow b {{ color: var(--accent); }}
    .table-frame {{
      overflow: hidden;
      border: 1px solid var(--line);
      border-radius: 24px;
      background: var(--surface);
      box-shadow: var(--shadow);
      backdrop-filter: blur(18px);
    }}
    table {{ width: 100%; border-collapse: collapse; }}
    thead th {{
      padding: 16px 18px;
      color: var(--muted);
      background: rgba(11, 107, 97, 0.045);
      border-bottom: 1px solid var(--line);
      font-size: 0.72rem;
      letter-spacing: 0.1em;
      text-align: left;
      text-transform: uppercase;
    }}
    tbody td {{ padding: 18px; border-bottom: 1px solid var(--line); vertical-align: top; font-size: 0.9rem; }}
    tbody:last-child tr:last-child td {{ border-bottom: 0; }}
    .portfolio-row th {{ padding: 16px 18px; color: var(--brand-dark); background: rgba(11, 107, 97, 0.075); text-align: left; }}
    .portfolio-row th span {{ font-family: Georgia, serif; font-size: 1.1rem; font-weight: 600; }}
    .portfolio-row small {{ margin-left: 10px; color: var(--muted); font-weight: 500; }}
    .row-number {{ color: var(--accent); font-family: Georgia, serif; font-size: 1.15rem; }}
    .app-name {{ font-weight: 750; letter-spacing: -0.02em; white-space: nowrap; }}
    .domain, .slo-detail, .dependency {{ margin-top: 4px; color: var(--muted); font-size: 0.78rem; }}
    .slo {{ color: var(--brand-dark); font-weight: 800; }}
    .fault {{ display: inline-flex; padding: 4px 9px; border-radius: 999px; background: #f4e8d8; color: #7f4b17; font-size: 0.7rem; font-weight: 800; text-transform: uppercase; letter-spacing: 0.06em; }}
    .fault-not-ready {{ background: #e9e2f4; color: #60447b; }}
    .fault-error {{ background: #f4dddd; color: #873c3c; }}
    .value-cell {{ max-width: 380px; color: #405351; }}
    .actions {{ display: flex; flex-wrap: wrap; gap: 7px; min-width: 190px; }}
    .action {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      padding: 7px 10px;
      border: 1px solid var(--line);
      border-radius: 9px;
      color: var(--brand-dark);
      background: rgba(255,255,255,.7);
      font-size: 0.75rem;
      font-weight: 750;
      text-decoration: none;
      transition: transform 180ms cubic-bezier(.2,.8,.2,1), opacity 180ms ease;
    }}
    .action.primary {{ color: white; background: var(--brand); border-color: var(--brand); }}
    .action:hover {{ transform: translateY(-2px); }}
    .action:active {{ transform: translateY(0) scale(.97); }}
    .action:focus-visible {{ outline: 3px solid rgba(215, 138, 50, .45); outline-offset: 2px; }}
    footer {{ display: flex; justify-content: space-between; gap: 24px; margin-top: 30px; color: var(--muted); font-size: 0.8rem; }}
    footer a {{ color: var(--brand); font-weight: 700; text-underline-offset: 3px; }}
    @media (max-width: 900px) {{
      .shell {{ width: min(100% - 24px, 1480px); padding-top: 20px; }}
      header {{ align-items: flex-start; margin-bottom: 40px; }}
      .brand {{ max-width: 150px; font-size: .95rem; }}
      .brand-mark {{ flex: 0 0 38px; }}
      .status {{ max-width: 150px; align-items: flex-start; font-size: .76rem; }}
      .status-dot {{ flex: 0 0 8px; margin-top: 5px; }}
      .hero {{ grid-template-columns: 1fr; gap: 20px; margin-bottom: 32px; }}
      h1 {{ margin-top: 12px; font-size: clamp(2.7rem, 12vw, 4rem); }}
      .lede {{ font-size: .98rem; line-height: 1.6; }}
      .metric-card {{ padding: 20px; border-radius: 20px; }}
      .metric-grid {{ gap: 14px; }}
      .metric strong {{ font-size: 1.8rem; }}
      .metric span {{ font-size: .66rem; }}
      .flow {{ gap: 4px; margin-bottom: 18px; font-size: .72rem; }}
      .flow span {{ padding: 6px 8px; }}
      .table-frame {{ overflow: visible; border: 0; background: transparent; box-shadow: none; }}
      table, tbody, tr, td {{ display: block; width: 100%; }}
      thead {{ display: none; }}
      tbody {{ margin-bottom: 24px; border: 1px solid var(--line); border-radius: 20px; overflow: hidden; background: var(--surface); box-shadow: var(--shadow); }}
      tbody td {{ display: grid; grid-template-columns: 120px 1fr; gap: 16px; padding: 14px 18px; }}
      tbody td::before {{ content: attr(data-label); color: var(--muted); font-size: .7rem; font-weight: 800; letter-spacing: .08em; text-transform: uppercase; }}
      .portfolio-row th {{ display: flex; justify-content: space-between; }}
      .value-cell {{ max-width: none; }}
      .actions {{ min-width: 0; }}
      footer {{ flex-direction: column; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .action {{ transition: none; }}
    }}
  </style>
</head>
<body>
  <main class="shell">
    <header>
      <div class="brand">
        <span class="brand-mark" aria-hidden="true">S</span>
        <span>SRE Agent Showcase</span>
      </div>
      <div class="status"><span class="status-dot"></span>15 services deployed in West US 2</div>
    </header>
    <section class="hero">
      <div>
        <div class="eyebrow">Enterprise reliability portfolio</div>
        <h1>From alert to evidence to action.</h1>
        <p class="lede">
          Fifteen observable workloads show how Azure SRE Agent correlates telemetry,
          source, Azure resources, and runbooks before proposing a governed recovery.
        </p>
      </div>
      <aside class="metric-card" aria-label="Showcase metrics">
        <div class="metric-grid">
          <div class="metric"><strong>15</strong><span>Applications</span></div>
          <div class="metric"><strong>5</strong><span>Portfolios</span></div>
          <div class="metric"><strong>4</strong><span>Fault modes</span></div>
          <div class="metric"><strong>100%</strong><span>Runbook coverage</span></div>
        </div>
      </aside>
    </section>
    <div class="flow" aria-label="SRE Agent workflow">
      <span>Detect</span><b>→</b><span>Correlate</span><b>→</b><span>Diagnose</span><b>→</b>
      <span>Approve</span><b>→</b><span>Recover</span><b>→</b><span>Verify</span>
    </div>
    <section class="table-frame" aria-label="Application catalog">
      <table>
        <thead>
          <tr>
            <th>#</th>
            <th>Application</th>
            <th>SLO</th>
            <th>Incident</th>
            <th>How SRE Agent helps</th>
            <th>Explore</th>
          </tr>
        </thead>
        {table_rows}
      </table>
    </section>
    <footer>
      <span>Fault injection is disabled on the public deployment. Applications scale to zero.</span>
      <a href="{REPOSITORY_URL}">View specifications and source on GitHub</a>
    </footer>
  </main>
</body>
</html>"""


def render_application_page(request: Request, scenario: AppScenario) -> str:
    """Render an application-specific detail page."""
    application_url = _application_url(request, scenario.slug, scenario.slug)
    runbook_url = f"{REPOSITORY_URL}/blob/main/{scenario.runbook}"
    portfolio = PORTFOLIOS[scenario.slug]
    sre_value = SRE_AGENT_VALUE[scenario.slug]
    application_overview = APPLICATION_OVERVIEW[scenario.slug]
    expected_outcome = EXPECTED_OUTCOME[scenario.slug]
    return f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{escape(scenario.description)}">
  <title>{escape(scenario.name)} | SRE Agent Showcase</title>
  <style>
    :root {{
      --ink: #162b2a;
      --muted: #5d6f6d;
      --paper: #f7f5ee;
      --surface: rgba(255,255,255,.84);
      --line: rgba(22,43,42,.12);
      --brand: #0b6b61;
      --brand-dark: #064b45;
      --accent: #d78a32;
      --shadow: 0 1px 2px rgba(10,75,69,.05), 0 18px 50px rgba(10,75,69,.10);
    }}
    * {{ box-sizing: border-box; }}
    body {{
      margin: 0;
      min-height: 100vh;
      color: var(--ink);
      background:
        radial-gradient(circle at 8% 5%, rgba(215,138,50,.17), transparent 28rem),
        radial-gradient(circle at 92% 8%, rgba(11,107,97,.16), transparent 34rem),
        linear-gradient(180deg, #fbfaf6, var(--paper));
      font-family: "Segoe UI", Inter, Arial, sans-serif;
      line-height: 1.6;
    }}
    body::before {{
      content: "";
      position: fixed;
      inset: 0;
      pointer-events: none;
      opacity: .025;
      background-image: url("data:image/svg+xml,%3Csvg viewBox='0 0 180 180' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='.8' numOctaves='4' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)'/%3E%3C/svg%3E");
    }}
    .shell {{ width: min(1180px, calc(100% - 40px)); margin: 0 auto; padding: 30px 0 72px; }}
    header {{ display: flex; justify-content: space-between; align-items: center; gap: 20px; }}
    .brand {{
      display: inline-flex;
      align-items: center;
      gap: 12px;
      color: var(--ink);
      font-weight: 750;
      letter-spacing: -.02em;
      text-decoration: none;
    }}
    .brand-mark {{
      width: 38px;
      height: 38px;
      display: grid;
      place-items: center;
      border-radius: 12px;
      color: white;
      background: var(--brand);
      box-shadow: 0 8px 24px rgba(11,107,97,.24);
    }}
    .live {{ display: flex; align-items: center; gap: 9px; color: var(--muted); font-size: .85rem; }}
    .live::before {{
      content: "";
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: #37a26c;
      box-shadow: 0 0 0 5px rgba(55,162,108,.12);
    }}
    .hero {{ padding: 104px 0 58px; }}
    .eyebrow {{
      color: var(--brand);
      font-size: .78rem;
      font-weight: 800;
      letter-spacing: .14em;
      text-transform: uppercase;
    }}
    h1 {{
      margin: 14px 0 20px;
      font-family: Georgia, "Times New Roman", serif;
      font-size: clamp(3.6rem, 8vw, 7rem);
      font-weight: 500;
      letter-spacing: -.055em;
      line-height: .96;
    }}
    .description {{ max-width: 780px; margin: 0; color: var(--muted); font-size: 1.18rem; line-height: 1.75; }}
    .metrics {{ display: grid; grid-template-columns: repeat(4,1fr); gap: 14px; margin-bottom: 22px; }}
    .metric, .panel {{
      border: 1px solid var(--line);
      border-radius: 20px;
      background: var(--surface);
      box-shadow: var(--shadow);
      backdrop-filter: blur(18px);
    }}
    .metric {{ padding: 22px; }}
    .metric span {{ display: block; color: var(--muted); font-size: .7rem; font-weight: 750; letter-spacing: .1em; text-transform: uppercase; }}
    .metric strong {{ display: block; margin-top: 7px; color: var(--brand-dark); font-family: Georgia, serif; font-size: 1.7rem; font-weight: 500; }}
    .grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 22px; }}
    .panel {{ padding: 28px; }}
    .panel.wide {{ grid-column: 1 / -1; }}
    .panel-label {{ color: var(--accent); font-size: .72rem; font-weight: 800; letter-spacing: .12em; text-transform: uppercase; }}
    .panel h2 {{ margin: 10px 0 12px; font-family: Georgia, serif; font-size: 1.7rem; font-weight: 500; letter-spacing: -.025em; }}
    .panel p {{ margin: 0; color: var(--muted); }}
    .profile {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 18px; margin: 18px 0 0; }}
    .profile div {{ min-width: 0; }}
    .profile dt {{ color: var(--muted); font-size: .68rem; font-weight: 800; letter-spacing: .1em; text-transform: uppercase; }}
    .profile dd {{ margin: 5px 0 0; color: var(--brand-dark); font-weight: 700; overflow-wrap: anywhere; }}
    .workflow {{ margin: 22px 0; padding: 24px 28px; }}
    .steps {{ display: grid; grid-template-columns: repeat(6,1fr); gap: 10px; margin-top: 18px; }}
    .step {{ position: relative; padding-top: 32px; color: var(--muted); font-size: .76rem; }}
    .step::before {{
      content: attr(data-step);
      position: absolute;
      top: 0;
      left: 0;
      width: 24px;
      height: 24px;
      display: grid;
      place-items: center;
      border-radius: 50%;
      color: white;
      background: var(--brand);
      font-size: .68rem;
      font-weight: 800;
    }}
    .actions {{ display: flex; flex-wrap: wrap; gap: 10px; margin-top: 26px; }}
    .action {{
      display: inline-flex;
      align-items: center;
      justify-content: center;
      min-height: 44px;
      padding: 0 16px;
      border: 1px solid var(--line);
      border-radius: 11px;
      color: var(--brand-dark);
      background: rgba(255,255,255,.72);
      font-size: .82rem;
      font-weight: 750;
      text-decoration: none;
      transition: transform 180ms cubic-bezier(.2,.8,.2,1), opacity 180ms ease;
    }}
    .action.primary {{ color: white; border-color: var(--brand); background: var(--brand); }}
    .action:hover {{ transform: translateY(-2px); }}
    .action:active {{ transform: translateY(0) scale(.97); }}
    .action:focus-visible {{ outline: 3px solid rgba(215,138,50,.45); outline-offset: 2px; }}
    @media (max-width: 760px) {{
      .shell {{ width: min(100% - 24px, 1180px); padding-top: 20px; }}
      header {{ align-items: flex-start; }}
      .brand {{ max-width: 160px; }}
      .live {{ max-width: 130px; align-items: flex-start; font-size: .74rem; }}
      .live::before {{ flex: 0 0 8px; margin-top: 5px; }}
      .hero {{ padding: 72px 0 38px; }}
      h1 {{ font-size: clamp(3rem, 16vw, 4.7rem); }}
      .description {{ font-size: 1rem; }}
      .metrics {{ grid-template-columns: 1fr 1fr; }}
      .metric {{ padding: 18px; }}
      .metric strong {{ font-size: 1.35rem; }}
      .grid {{ grid-template-columns: 1fr; }}
      .panel.wide {{ grid-column: auto; }}
      .panel {{ padding: 22px; }}
      .profile {{ grid-template-columns: 1fr 1fr; }}
      .steps {{ grid-template-columns: 1fr 1fr 1fr; row-gap: 22px; }}
      .actions {{ display: grid; grid-template-columns: 1fr 1fr; }}
    }}
    @media (prefers-reduced-motion: reduce) {{
      .action {{ transition: none; }}
    }}
  </style>
</head>
<body>
  <main class="shell">
    <header>
      <a class="brand" href="{escape(application_url)}">
        <span class="brand-mark" aria-hidden="true">S</span>
        <span>SRE Agent Showcase</span>
      </a>
      <div class="live">Application healthy</div>
    </header>
    <section class="hero">
      <div class="eyebrow">{escape(portfolio)} · {escape(scenario.domain)}</div>
      <h1>{escape(scenario.name)}</h1>
      <p class="description">{escape(scenario.description)}</p>
      <div class="actions">
        <a class="action primary" href="{escape(application_url)}docs">Explore API</a>
        <a class="action" href="{escape(application_url)}api/metadata">View metadata</a>
        <a class="action" href="{escape(runbook_url)}">Open runbook</a>
        <a class="action" href="{escape(application_url)}">All applications</a>
      </div>
    </section>
    <section class="metrics" aria-label="Service objectives and incident context">
      <div class="metric"><span>Availability SLO</span><strong>{scenario.slo_availability:.2f}%</strong></div>
      <div class="metric"><span>Latency SLO</span><strong>&lt; {scenario.slo_latency_ms} ms</strong></div>
      <div class="metric"><span>Fault mode</span><strong>{escape(scenario.default_fault.replace("-", " ").title())}</strong></div>
      <div class="metric"><span>Dependency</span><strong>{escape(scenario.dependency)}</strong></div>
    </section>
    <section class="grid">
      <article class="panel wide">
        <div class="panel-label">Application overview</div>
        <h2>What this service does</h2>
        <p>{escape(application_overview)}</p>
        <dl class="profile">
          <div><dt>Business operation</dt><dd>{escape(scenario.operation)}</dd></div>
          <div><dt>Primary dependency</dt><dd>{escape(scenario.dependency)}</dd></div>
          <div><dt>Telemetry identity</dt><dd>{escape(scenario.slug)}</dd></div>
          <div><dt>Incident simulation</dt><dd>{escape(scenario.default_fault.replace("-", " ").title())}</dd></div>
        </dl>
      </article>
      <article class="panel">
        <div class="panel-label">Business impact</div>
        <h2>Why the incident matters</h2>
        <p>{escape(scenario.business_impact)}</p>
      </article>
      <article class="panel">
        <div class="panel-label">Recovery target</div>
        <h2>Expected outcome</h2>
        <p>{escape(expected_outcome)}</p>
      </article>
      <article class="panel wide">
        <div class="panel-label">Azure SRE Agent</div>
        <h2>How the agent helps</h2>
        <p>{escape(sre_value)}</p>
      </article>
    </section>
    <section class="panel workflow">
      <div class="panel-label">Governed response</div>
      <h2>From alert to verified recovery</h2>
      <div class="steps">
        <div class="step" data-step="1">Receive the matching Azure Monitor alert</div>
        <div class="step" data-step="2">Correlate telemetry, source, and Azure context</div>
        <div class="step" data-step="3">Identify probable cause and business impact</div>
        <div class="step" data-step="4">Propose a reversible mitigation</div>
        <div class="step" data-step="5">Request operator approval in Review mode</div>
        <div class="step" data-step="6">Verify readiness and business traffic</div>
      </div>
    </section>
  </main>
</body>
</html>"""
