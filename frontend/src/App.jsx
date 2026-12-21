import { useEffect, useMemo, useState } from "react";

import {
  Activity,
  ArrowUpRight,
  BarChart3,
  Building2,
  ChevronDown,
  CircleHelp,
  Command,
  Database,
  FileText,
  LayoutDashboard,
  LoaderCircle,
  Menu,
  MessageSquareText,
  Send,
  ShieldCheck,
  Sparkles,
  Wifi,
  X,
} from "lucide-react";

import {
  ResponsiveContainer,
  BarChart,
  Bar,
  XAxis,
  YAxis,
  Tooltip,
  CartesianGrid,
} from "recharts";

import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

import {
  getCompanies,
  getHealth,
  sendChatMessage,
  getFinancialYears,
  getCompanyAnalytics,
} from "./services/api";

import "./App.css";

const NAV_ITEMS = [
  { label: "Overview", icon: LayoutDashboard },
  { label: "AI Research", icon: MessageSquareText },
  { label: "Companies", icon: Building2 },
  { label: "Analytics", icon: BarChart3 },
];

const SUGGESTIONS = [
  "Analyze TCS financial performance for FY2024-25",
  "Explain TCS technology strategy and business priorities",
  "Compare the financial position of TCS and Infosys",
];

function App() {
  const [health, setHealth] = useState(null);
  const [companies, setCompanies] = useState([]);
  const [loadError, setLoadError] = useState("");

  const [activeNav, setActiveNav] = useState("Overview");
  const [selectedCompany, setSelectedCompany] = useState("TCS");

  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [chatLoading, setChatLoading] = useState(false);
  const [mobileNavOpen, setMobileNavOpen] = useState(false);

  useEffect(() => {
    let mounted = true;

    async function loadDashboard() {
      try {
        const [healthData, companyData] = await Promise.all([
          getHealth(),
          getCompanies(),
        ]);

        if (!mounted) return;

        setHealth(healthData);
        setCompanies(companyData);
        setLoadError("");
      } catch {
        if (mounted) {
          setLoadError(
            "Unable to connect to the backend. Check that FastAPI is running on port 8000."
          );
        }
      }
    }

    loadDashboard();

    return () => {
      mounted = false;
    };
  }, []);

  const selectedCompanyData = useMemo(
    () =>
      companies.find(
        (company) => company.ticker === selectedCompany
      ),
    [companies, selectedCompany]
  );

  async function submitQuestion(value = question) {
    const trimmed = value.trim();

    if (!trimmed || chatLoading) return;

    setActiveNav("AI Research");
    setQuestion("");

    setMessages((current) => [
      ...current,
      {
        role: "user",
        content: trimmed,
      },
    ]);

    setChatLoading(true);

    try {
      const result = await sendChatMessage(trimmed);

      setMessages((current) => [
        ...current,
        {
          role: "assistant",
          content: result.answer || "The workflow returned no answer.",
          agents: result.agents_executed || [],
          ticker: result.ticker,
          status: result.status,
        },
      ]);
    } catch (error) {
      const detail =
        error?.response?.data?.detail ||
        "The request could not be completed. Please check the API and try again.";

      setMessages((current) => [
        ...current,
        {
          role: "error",
          content: detail,
        },
      ]);
    } finally {
      setChatLoading(false);
    }
  }

  function navigate(label) {
    setActiveNav(label);
    setMobileNavOpen(false);
  }

  return (
    <div className="app-shell">

      {/* SIDEBAR */}

      <aside className={`sidebar ${mobileNavOpen ? "sidebar-open" : ""}`}>

        <div className="brand">
          <div className="brand-mark">
            <Command size={20} />
          </div>

          <div>
            <div className="brand-name">FINCOPILOT</div>
            <div className="brand-caption">
              INTELLIGENCE PLATFORM
            </div>
          </div>

          <button
            className="icon-button mobile-close"
            onClick={() => setMobileNavOpen(false)}
            aria-label="Close navigation"
          >
            <X size={18} />
          </button>
        </div>

        <div className="workspace-label">WORKSPACE</div>

        <nav className="nav-list">
          {NAV_ITEMS.map(({ label, icon: Icon }) => (
            <button
              key={label}
              className={`nav-item ${
                activeNav === label ? "active" : ""
              }`}
              onClick={() => navigate(label)}
            >
              <Icon size={18} />

              <span>{label}</span>

              {label === "AI Research" && (
                <span className="nav-new">AI</span>
              )}
            </button>
          ))}
        </nav>

        <div className="sidebar-bottom">

          <div className="sidebar-status">
            <div className="status-icon">
              <ShieldCheck size={17} />
            </div>

            <div>
              <strong>System status</strong>
              <span>
                {health?.status === "healthy"
                  ? "All systems operational"
                  : "Checking connection"}
              </span>
            </div>

            <span
              className={`status-dot ${
                health?.status === "healthy" ? "online" : ""
              }`}
            />
          </div>

          <div className="sidebar-footer">
            <span>FINCOPILOT</span>
            <span>VERSION 1.0.0</span>
          </div>

        </div>
      </aside>

      {mobileNavOpen && (
        <button
          className="mobile-overlay"
          onClick={() => setMobileNavOpen(false)}
          aria-label="Close menu"
        />
      )}

      {/* MAIN PANEL */}

      <main className="main-panel">

        {/* TOPBAR */}

        <header className="topbar">

          <div className="topbar-left">

            <button
              className="icon-button menu-toggle"
              onClick={() => setMobileNavOpen(true)}
              aria-label="Open navigation"
            >
              <Menu size={20} />
            </button>

            <div className="breadcrumb">
              Workspace <span>/</span> <strong>{activeNav}</strong>
            </div>

          </div>

          <div className="topbar-right">

            <div
              className={`connection-pill ${
                health?.status === "healthy" ? "connected" : ""
              }`}
            >
              <span className="status-dot" />

              {health?.status === "healthy"
                ? "API Connected"
                : "API Offline"}
            </div>

            <div className="avatar">P</div>

          </div>
        </header>

        {/* PAGE CONTENT */}

        <div className="page-content">

          {loadError && (
            <div className="alert-banner">
              <Wifi size={17} />
              {loadError}
            </div>
          )}

          {/* OVERVIEW */}

          {activeNav === "Overview" && (
            <>

              <section className="page-heading">

                <div>
                  <div className="eyebrow">
                    <span className="eyebrow-line" />
                    FINANCIAL INTELLIGENCE
                  </div>

                  <h1>Good to see you.</h1>

                  <p>
                    Your financial research workspace, powered by agentic AI.
                  </p>
                </div>

                <button
                  className="primary-button"
                  onClick={() => navigate("AI Research")}
                >
                  <Sparkles size={16} />
                  Start AI research
                  <ArrowUpRight size={16} />
                </button>

              </section>

              <section className="welcome-banner">

                <div className="welcome-content">

                  <div className="banner-tag">
                    <Sparkles size={13} />
                    AGENTIC FINANCIAL INTELLIGENCE
                  </div>

                  <h2>
                    Make better decisions
                    <br />
                    <span>with financial clarity.</span>
                  </h2>

                  <p>
                    Query financial statements, explore company performance,
                    and research annual reports through one intelligent workspace.
                  </p>

                  <button
                    className="banner-button"
                    onClick={() => navigate("AI Research")}
                  >
                    Ask your copilot
                    <ArrowUpRight size={15} />
                  </button>

                </div>

                <div className="banner-visual" aria-hidden="true">
                  <div className="orbit orbit-one" />
                  <div className="orbit orbit-two" />

                  <div className="orbit-core">
                    <Command size={38} />
                  </div>

                  <div className="orbit-node node-one">
                    <Database size={17} />
                  </div>

                  <div className="orbit-node node-two">
                    <BarChart3 size={17} />
                  </div>

                  <div className="orbit-node node-three">
                    <FileText size={17} />
                  </div>
                </div>

              </section>

              <section className="section-block">

                <div className="section-heading">

                  <div>
                    <h3>Platform overview</h3>
                    <p>Live system and data availability</p>
                  </div>

                  <span className="live-label">
                    <span className="status-dot online" />
                    LIVE STATUS
                  </span>

                </div>

                <div className="overview-grid">

                  <div className="metric-card">
                    <div className="metric-top">
                      <span>Backend service</span>
                      <Activity size={17} />
                    </div>

                    <div className="metric-value metric-text">
                      {health?.status === "healthy"
                        ? "Operational"
                        : "Checking..."}
                    </div>

                    <div className="metric-foot">
                      <span className="mini-indicator" />
                      FastAPI service
                    </div>
                  </div>

                  <div className="metric-card">
                    <div className="metric-top">
                      <span>Database</span>
                      <Database size={17} />
                    </div>

                    <div className="metric-value metric-text">
                      {health?.database === "connected"
                        ? "Connected"
                        : "Checking..."}
                    </div>

                    <div className="metric-foot">
                      <span className="mini-indicator" />
                      PostgreSQL connection
                    </div>
                  </div>

                  <div className="metric-card">
                    <div className="metric-top">
                      <span>Tracked companies</span>
                      <Building2 size={17} />
                    </div>

                    <div className="metric-value">
                      {companies.length}
                      <small> companies</small>
                    </div>

                    <div className="metric-foot">
                      Retrieved from PostgreSQL
                    </div>
                  </div>

                  <div className="metric-card">
                    <div className="metric-top">
                      <span>Financial KPIs</span>
                      <BarChart3 size={17} />
                    </div>

                    <div className="metric-value metric-muted">
                      8
                    </div>

                    <div className="metric-foot">
                      Calculated financial indicators
                    </div>
                  </div>

                </div>
              </section>

              <section className="section-block">

                <div className="section-heading">
                  <div>
                    <h3>Company universe</h3>
                    <p>
                      Companies currently registered in your database
                    </p>
                  </div>

                  <button
                    className="text-button"
                    onClick={() => navigate("Companies")}
                  >
                    View all <ArrowUpRight size={14} />
                  </button>
                </div>

                <CompanyGrid
                  companies={companies}
                  onSelect={(ticker) => {
                    setSelectedCompany(ticker);
                    navigate("AI Research");
                    setQuestion(
                      `Analyze ${ticker} financial performance`
                    );
                  }}
                />

              </section>

              <section className="bottom-callout">

                <div className="callout-icon">
                  <MessageSquareText size={20} />
                </div>

                <div>
                  <strong>Have a question about a company?</strong>
                  <p>
                    Ask the AI copilot to combine financial data with
                    annual-report research.
                  </p>
                </div>

                <button onClick={() => navigate("AI Research")}>
                  Open AI Research
                  <ArrowUpRight size={15} />
                </button>

              </section>

            </>
          )}

          {/* COMPANIES */}

          {activeNav === "Companies" && (
            <>

              <section className="page-heading">

                <div>
                  <div className="eyebrow">
                    <span className="eyebrow-line" />
                    COMPANY DIRECTORY
                  </div>

                  <h1>Companies</h1>

                  <p>
                    Explore the companies registered in your financial database.
                  </p>
                </div>

                <div className="count-chip">
                  <Building2 size={16} />
                  {companies.length} tracked
                </div>

              </section>

              <CompanyGrid
                companies={companies}
                onSelect={(ticker) => {
                  setSelectedCompany(ticker);
                  setQuestion(`Analyze ${ticker} financial performance`);
                  navigate("AI Research");
                }}
              />

            </>
          )}

          {/* ANALYTICS */}

          {activeNav === "Analytics" && (
            <AnalyticsDashboard
              companies={companies}
              selectedCompany={selectedCompany}
              onCompanyChange={setSelectedCompany}
            />
          )}

          {/* AI RESEARCH */}

          {activeNav === "AI Research" && (
            <>

              <section className="page-heading chat-heading">

                <div>
                  <div className="eyebrow">
                    <span className="eyebrow-line" />
                    AGENTIC RESEARCH ENGINE
                  </div>

                  <h1>AI Research</h1>

                  <p>
                    Ask questions across financial data and annual-report knowledge.
                  </p>
                </div>

                <div className="agent-status">
                  <span className="status-dot online" />
                  MULTI-AGENT SYSTEM
                </div>

              </section>

              <div className="research-layout">

                {/* CHAT PANEL */}

                <section className="chat-panel">

                  <div className="chat-panel-header">

                    <div className="assistant-avatar">
                      <Sparkles size={18} />
                    </div>

                    <div>
                      <strong>Financial Copilot</strong>
                      <span>SQL · Analytics · RAG agents</span>
                    </div>

                    <span className="ready-badge">
                      <span className="status-dot online" />
                      READY
                    </span>

                  </div>

                  <div className="chat-messages">

                    {messages.length === 0 ? (
                      <div className="chat-welcome">

                        <div className="welcome-spark">
                          <Sparkles size={23} />
                        </div>

                        <h2>What would you like to research?</h2>

                        <p>
                          Ask about company performance, financial ratios,
                          business priorities, technology strategy or
                          annual-report disclosures.
                        </p>

                        <div className="suggestion-list">
                          {SUGGESTIONS.map((item) => (
                            <button
                              key={item}
                              onClick={() => submitQuestion(item)}
                            >
                              {item}
                              <ArrowUpRight size={14} />
                            </button>
                          ))}
                        </div>

                      </div>
                    ) : (
                      messages.map((message, index) => (
                        <div
                          key={index}
                          className={`message-row ${message.role}`}
                        >

                          <div className="message-avatar">
                            {message.role === "user"
                              ? "P"
                              : <Sparkles size={15} />}
                          </div>

                          <div className="message-content">

                            <div className="message-role">
                              {message.role === "user"
                                ? "YOU"
                                : message.role === "error"
                                  ? "REQUEST ERROR"
                                  : "FINANCIAL COPILOT"}
                            </div>

                            <div className="message-bubble">

                              {message.role === "user" ||
                              message.role === "error" ? (
                                message.content
                              ) : (
                                <ReactMarkdown
                                  remarkPlugins={[remarkGfm]}
                                >
                                  {typeof message.content === "string"
                                    ? message.content.replace(
                                        /\\([*_`])/g,
                                        "$1"
                                      )
                                    : ""}
                                </ReactMarkdown>
                              )}

                            </div>

                            {message.agents?.length > 0 && (
                              <div className="agent-tags">
                                {message.agents.map((agent) => (
                                  <span key={agent}>{agent}</span>
                                ))}
                              </div>
                            )}

                          </div>

                        </div>
                      ))
                    )}

                    {chatLoading && (
                      <div className="message-row assistant">

                        <div className="message-avatar">
                          <Sparkles size={15} />
                        </div>

                        <div className="message-content">

                          <div className="message-role">
                            FINANCIAL COPILOT
                          </div>

                          <div className="typing-indicator">
                            <LoaderCircle
                              size={16}
                              className="spin"
                            />
                            Researching your question...
                          </div>

                        </div>

                      </div>
                    )}

                  </div>

                  {/* CHAT INPUT */}

                  <form
                    className="chat-composer"
                    onSubmit={(event) => {
                      event.preventDefault();
                      submitQuestion();
                    }}
                  >

                    <input
                      value={question}
                      onChange={(event) =>
                        setQuestion(event.target.value)
                      }
                      placeholder="Ask about financial performance, strategy, risks..."
                      maxLength={4000}
                    />

                    <button
                      type="submit"
                      disabled={!question.trim() || chatLoading}
                      aria-label="Send message"
                    >
                      <Send size={17} />
                    </button>

                  </form>

                  <div className="chat-disclaimer">
                    AI-generated research can contain errors.
                    Verify important figures against cited source documents.
                  </div>

                </section>

                {/* RESEARCH SIDEBAR */}

                <aside className="research-aside">

                  <div className="aside-card">

                    <div className="aside-title">
                      <Building2 size={17} />
                      Research context
                    </div>

                    <label htmlFor="company-select">
                      SELECT COMPANY
                    </label>

                    <div className="select-wrap">

                      <select
                        id="company-select"
                        value={selectedCompany}
                        onChange={(event) =>
                          setSelectedCompany(event.target.value)
                        }
                      >
                        <option value="">Choose a company</option>

                        {companies.map((company) => (
                          <option
                            key={company.id}
                            value={company.ticker}
                          >
                            {company.ticker} — {company.company_name}
                          </option>
                        ))}
                      </select>

                      <ChevronDown size={15} />

                    </div>

                    {selectedCompanyData ? (
                      <div className="selected-company">
                        <strong>
                          {selectedCompanyData.company_name}
                        </strong>

                        <span>
                          {selectedCompanyData.sector ||
                            "Sector not specified"}
                        </span>

                        <small>
                          {selectedCompanyData.ticker}
                        </small>
                      </div>
                    ) : (
                      <p className="aside-hint">
                        Choose a company to keep it in context.
                        You can also mention its ticker in your question.
                      </p>
                    )}

                  </div>

                  <div className="aside-card">

                    <div className="aside-title">
                      <Database size={17} />
                      Connected agents
                    </div>

                    <div className="agent-row">
                      <span className="agent-symbol">SQL</span>
                      <div>
                        <strong>SQL Agent</strong>
                        <small>Structured financial records</small>
                      </div>
                      <span className="status-dot online" />
                    </div>

                    <div className="agent-row">
                      <span className="agent-symbol">AN</span>
                      <div>
                        <strong>Analytics Agent</strong>
                        <small>Financial KPI calculations</small>
                      </div>
                      <span className="status-dot online" />
                    </div>

                    <div className="agent-row">
                      <span className="agent-symbol">RAG</span>
                      <div>
                        <strong>RAG Agent</strong>
                        <small>Annual-report research</small>
                      </div>
                      <span className="status-dot online" />
                    </div>

                  </div>

                  <div className="aside-note">
                    <CircleHelp size={16} />
                    <p>
                      Try asking a mixed question to combine numerical
                      analysis with qualitative annual-report research.
                    </p>
                  </div>

                </aside>

              </div>

            </>
          )}

          <footer className="page-footer">
            <span>FINCOPILOT © 2026</span>
            <span>BUILT FOR FINANCIAL INTELLIGENCE</span>
          </footer>

        </div>
      </main>
    </div>
  );
}


/* =========================================
   ANALYTICS DASHBOARD COMPONENT
========================================= */

function AnalyticsDashboard({
  companies,
  selectedCompany,
  onCompanyChange,
}) {
  const [years, setYears] = useState([]);
  const [selectedYear, setSelectedYear] = useState("");
  const [analytics, setAnalytics] = useState(null);

  const [yearsLoading, setYearsLoading] = useState(false);
  const [analyticsLoading, setAnalyticsLoading] = useState(false);

  const [error, setError] = useState("");

  // Load financial years whenever the selected company changes.
  useEffect(() => {
    let active = true;

    async function loadYears() {
      if (!selectedCompany) {
        setYears([]);
        setSelectedYear("");
        setAnalytics(null);
        return;
      }

      setYearsLoading(true);
      setError("");
      setAnalytics(null);
      setYears([]);
      setSelectedYear("");

      try {
        const response = await getFinancialYears(selectedCompany);

        if (!active) return;

        const availableYears = response.financial_years || [];

        setYears(availableYears);

        if (availableYears.length > 0) {
          setSelectedYear(availableYears[0]);
        }
      } catch (err) {
        if (active) {
          setError(
            err?.response?.data?.detail ||
              "Unable to retrieve financial years."
          );
        }
      } finally {
        if (active) {
          setYearsLoading(false);
        }
      }
    }

    loadYears();

    return () => {
      active = false;
    };
  }, [selectedCompany]);

  // Load KPI and financial values.
  useEffect(() => {
    let active = true;

    async function loadAnalytics() {
      if (!selectedCompany || !selectedYear) {
        setAnalytics(null);
        return;
      }

      setAnalyticsLoading(true);
      setError("");
      setAnalytics(null);

      try {
        const response = await getCompanyAnalytics(
          selectedCompany,
          selectedYear
        );

        if (active) {
          setAnalytics(response);
        }
      } catch (err) {
        if (active) {
          setError(
            err?.response?.data?.detail ||
              "Unable to retrieve financial analytics."
          );
        }
      } finally {
        if (active) {
          setAnalyticsLoading(false);
        }
      }
    }

    loadAnalytics();

    return () => {
      active = false;
    };
  }, [selectedCompany, selectedYear]);

  const kpis = analytics?.kpis || {};
  const financials = analytics?.financials || {};

  const formatValue = (value) => {
    if (value === null || value === undefined) return "—";

    const number = Number(value);

    if (!Number.isFinite(number)) return "—";

    return number.toLocaleString("en-IN", {
      maximumFractionDigits: 2,
    });
  };

  const kpiDefinitions = [
    {
      key: "net_profit_margin",
      label: "Net Profit Margin",
      type: "percentage",
      description: "Net profit relative to revenue",
    },
    {
      key: "return_on_assets",
      label: "Return on Assets",
      type: "percentage",
      description: "Profitability relative to assets",
    },
    {
      key: "return_on_equity",
      label: "Return on Equity",
      type: "percentage",
      description: "Return generated on equity",
    },
    {
      key: "current_ratio",
      label: "Current Ratio",
      type: "multiple",
      description: "Current assets / current liabilities",
    },
    {
      key: "quick_ratio",
      label: "Quick Ratio",
      type: "multiple",
      description: "Short-term liquidity indicator",
    },
    {
      key: "asset_turnover",
      label: "Asset Turnover",
      type: "multiple",
      description: "Revenue generated per unit of assets",
    },
    {
      key: "operating_cash_flow_to_net_income",
      label: "Operating Cash Flow",
      type: "multiple",
      description: "Operating cash flow / net income",
    },
    {
      key: "cash_to_current_liabilities",
      label: "Cash Coverage",
      type: "multiple",
      description: "Cash / current liabilities",
    },
  ];

  function formatKPI(value, type) {
    if (value === null || value === undefined) return "—";

    const number = Number(value);

    if (!Number.isFinite(number)) return "—";

    if (type === "percentage") {
      return `${(number * 100).toFixed(2)}%`;
    }

    return `${number.toFixed(2)}x`;
  }

  const revenueChartData = [
    {
      name: "Revenue",
      value: financials.revenue_from_operations,
    },
    {
      name: "Net Profit",
      value: financials.profit_for_the_year,
    },
  ].filter(
    (item) => item.value !== null && item.value !== undefined
  );

  const balanceChartData = [
    {
      name: "Total Assets",
      value: financials.total_assets,
    },
    {
      name: "Total Equity",
      value: financials.total_equity,
    },
  ].filter(
    (item) => item.value !== null && item.value !== undefined
  );

  const selectedCompanyData = companies.find(
    (company) => company.ticker === selectedCompany
  );

  return (
    <>

      <section className="page-heading">
        <div>
          <div className="eyebrow">
            <span className="eyebrow-line" />
            FINANCIAL PERFORMANCE
          </div>

          <h1>Analytics</h1>

          <p>
            Explore financial performance, profitability,
            liquidity and company fundamentals.
          </p>
        </div>
      </section>

      {/* COMPANY AND YEAR FILTERS */}

      <section className="analytics-filters">

        <div className="analytics-filter">
          <label htmlFor="analytics-company">
            SELECT COMPANY
          </label>

          <select
            id="analytics-company"
            value={selectedCompany}
            onChange={(event) =>
              onCompanyChange(event.target.value)
            }
          >
            <option value="">Choose company</option>

            {companies.map((company) => (
              <option
                key={company.id}
                value={company.ticker}
              >
                {company.ticker} — {company.company_name}
              </option>
            ))}
          </select>
        </div>

        <div className="analytics-filter">
          <label htmlFor="analytics-year">
            FINANCIAL YEAR
          </label>

          <select
            id="analytics-year"
            value={selectedYear}
            onChange={(event) =>
              setSelectedYear(event.target.value)
            }
            disabled={yearsLoading || years.length === 0}
          >
            {years.length === 0 ? (
              <option value="">No years available</option>
            ) : (
              years.map((year) => (
                <option key={year} value={year}>
                  {year}
                </option>
              ))
            )}
          </select>
        </div>

        {analytics && (
          <div className="analytics-scope">
            <span className="status-dot online" />
            {analytics.reporting_scope || "Financial data"}
          </div>
        )}

      </section>

      {/* LOADING */}

      {(yearsLoading || analyticsLoading) && (
        <div className="analytics-message">
          <LoaderCircle size={20} className="spin" />
          Loading financial analytics...
        </div>
      )}

      {/* ERROR */}

      {error && (
        <div className="alert-banner analytics-error">
          <CircleHelp size={17} />
          {error}
        </div>
      )}

      {/* NO DATA */}

      {!yearsLoading &&
        !analyticsLoading &&
        !error &&
        (!selectedCompany || years.length === 0) && (
          <div className="empty-state">

            <div className="empty-icon">
              <BarChart3 size={25} />
            </div>

            <h3>No financial data available</h3>

            <p>
              {selectedCompany
                ? `No financial years are currently available for ${selectedCompany}.`
                : "Select a company to explore its available financial analytics."}
            </p>

          </div>
        )}

      {/* ANALYTICS RESULTS */}

      {analytics && !analyticsLoading && (
        <>

          <section className="analytics-company-banner">

            <div>
              <span className="analytics-company-label">
                SELECTED COMPANY
              </span>

              <h2>
                {selectedCompanyData?.company_name ||
                  selectedCompany}
              </h2>

              <p>
                {selectedCompany} · {selectedYear}
              </p>
            </div>

            <div className="analytics-record-count">
              <strong>
                {analytics.available_metrics ?? "—"}
              </strong>

              <span>Available metrics</span>
            </div>

          </section>

          {/* KPI CARDS */}

          <section className="section-block">

            <div className="section-heading">
              <div>
                <h3>Financial performance indicators</h3>
                <p>
                  Calculated financial ratios for {selectedYear}
                </p>
              </div>
            </div>

            <div className="analytics-kpi-grid">

              {kpiDefinitions.map((kpi) => (
                <div
                  className="analytics-kpi-card"
                  key={kpi.key}
                >

                  <div className="analytics-kpi-top">
                    <span>{kpi.label}</span>
                    <BarChart3 size={17} />
                  </div>

                  <strong>
                    {formatKPI(kpis[kpi.key], kpi.type)}
                  </strong>

                  <p>{kpi.description}</p>

                </div>
              ))}

            </div>

          </section>

          {/* CHARTS */}

          <section className="section-block">

            <div className="section-heading">
              <div>
                <h3>Financial overview</h3>
                <p>
                  Reported financial values in ₹ crore
                </p>
              </div>
            </div>

            <div className="analytics-chart-grid">

              <div className="analytics-chart-card">

                <h3>Revenue vs Net Profit</h3>
                <p>Financial performance comparison</p>

                {revenueChartData.length > 0 ? (
                  <ResponsiveContainer
                    width="100%"
                    height={280}
                  >
                    <BarChart data={revenueChartData}>

                      <CartesianGrid
                        strokeDasharray="3 3"
                        vertical={false}
                      />

                      <XAxis
                        dataKey="name"
                        tick={{ fontSize: 12 }}
                      />

                      <YAxis
                        tick={{ fontSize: 11 }}
                      />

                      <Tooltip
                        formatter={(value) => [
                          `₹${formatValue(value)} crore`,
                          "Amount",
                        ]}
                      />

                      <Bar
                        dataKey="value"
                        name="Amount"
                        fill="#6887e8"
                        radius={[6, 6, 0, 0]}
                      />

                    </BarChart>
                  </ResponsiveContainer>
                ) : (
                  <div className="analytics-no-chart">
                    Financial values unavailable.
                  </div>
                )}

              </div>

              <div className="analytics-chart-card">

                <h3>Assets vs Equity</h3>
                <p>Balance sheet overview</p>

                {balanceChartData.length > 0 ? (
                  <ResponsiveContainer
                    width="100%"
                    height={280}
                  >
                    <BarChart data={balanceChartData}>

                      <CartesianGrid
                        strokeDasharray="3 3"
                        vertical={false}
                      />

                      <XAxis
                        dataKey="name"
                        tick={{ fontSize: 12 }}
                      />

                      <YAxis
                        tick={{ fontSize: 11 }}
                      />

                      <Tooltip
                        formatter={(value) => [
                          `₹${formatValue(value)} crore`,
                          "Amount",
                        ]}
                      />

                      <Bar
                        dataKey="value"
                        name="Amount"
                        fill="#39a88c"
                        radius={[6, 6, 0, 0]}
                      />

                    </BarChart>
                  </ResponsiveContainer>
                ) : (
                  <div className="analytics-no-chart">
                    Balance sheet values unavailable.
                  </div>
                )}

              </div>

            </div>

          </section>

          {/* FINANCIAL SUMMARY */}

          <section className="section-block">

            <div className="section-heading">
              <div>
                <h3>Financial statement summary</h3>
                <p>
                  Key reported figures from the financial database
                </p>
              </div>
            </div>

            <div className="analytics-summary-grid">

              {[
                {
                  label: "Revenue from Operations",
                  key: "revenue_from_operations",
                },
                {
                  label: "Profit for the Year",
                  key: "profit_for_the_year",
                },
                {
                  label: "Total Assets",
                  key: "total_assets",
                },
                {
                  label: "Total Equity",
                  key: "total_equity",
                },
                {
                  label: "Operating Cash Flow",
                  key: "net_cash_from_operating_activities",
                },
              ].map((item) => (
                <div
                  className="analytics-summary-row"
                  key={item.key}
                >

                  <span>{item.label}</span>

                  <strong>
                    {financials[item.key] !== null &&
                    financials[item.key] !== undefined
                      ? `₹ ${formatValue(financials[item.key])} Cr`
                      : "—"}
                  </strong>

                </div>
              ))}

            </div>

          </section>

          <div className="analytics-disclaimer">
            <CircleHelp size={15} />

            <span>
              Figures are retrieved from the connected financial database.
              Verify important financial decisions against the original
              annual report.
            </span>
          </div>

        </>
      )}

    </>
  );
}


/* =========================================
   COMPANY GRID
========================================= */

function CompanyGrid({ companies, onSelect }) {
  if (!companies.length) {
    return (
      <div className="empty-inline">
        No company records are currently available from the database.
      </div>
    );
  }

  return (
    <div className="company-grid">

      {companies.map((company) => (
        <button
          className="company-card"
          key={company.id}
          onClick={() => onSelect(company.ticker)}
        >

          <div className="company-card-top">
            <div className="company-symbol">
              {company.ticker.slice(0, 2)}
            </div>

            <ArrowUpRight size={16} />
          </div>

          <strong>{company.company_name}</strong>

          <span>{company.ticker}</span>

          <div className="company-card-bottom">
            <span>
              {company.sector || "Sector not specified"}
            </span>

            <span className="company-open">
              RESEARCH <ArrowUpRight size={12} />
            </span>
          </div>

        </button>
      ))}

    </div>
  );
}

export default App;
