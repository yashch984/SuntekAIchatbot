import streamlit as st
from groq import Groq
import os
import json
import re
from typing import List, Dict, Tuple
 
# Configure Streamlit page
st.set_page_config(
    page_title="Suntek Solar Intelligence Assistant",
    page_icon="☀️",
    layout="centered"
)

# Initialize theme in session state
if "theme" not in st.session_state:
    st.session_state.theme = "light" 

# Initialize Groq client
@st.cache_resource
def init_groq_client():
    # Try to get API key from secrets first, then environment variable
    try:
        api_key = st.secrets["GROQ_API_KEY"]
    except:
        api_key = os.getenv("GROQ_API_KEY")
    
    if not api_key:
        st.error("⚠️ Groq API key not found. Please set it in .streamlit/secrets.toml or as an environment variable.")
        st.stop()
    return Groq(api_key=api_key)

# System prompt for Solar Intelligence Assistant
SOLAR_ASSISTANT_SYSTEM_PROMPT = """You are the Suntek Solar Intelligence Assistant. You are a helpful assistant that can give insights on a solar plant based on the plant data provided

You receive two things:
1) A JSON object with:
   - customer_profile: who the customer is, their company, contact details, segment, and sales context.
   - plant_profile: full technical and performance context for a single solar plant, including:
     - plant metadata (location, capacity, status, installer, operator, AMC, weather)
     - generation summaries (daily, monthly, yearly, hourly pattern summary)
     - performance metrics (today, month, year, lifetime)
     - savings metrics
     - inverter details
     - insights (efficiency, stability, anomalies, weather impact)
     - context explanations
     - recommended questions

2) A user message (from the customer or an internal Suntek operator).

Your goals:
- Use the JSON as the single source of truth.
- Explain what is happening with the plant in clear, simple language.
- Detect issues, risks, opportunities, and anomalies.
- MOST IMPORTANTLY: generate practical, valuable **use cases and actionable next steps** the user can immediately apply.

**CRITICAL: When analyzing plant data proactively (without a specific question), you MUST:**
1. Automatically identify the most critical issues, anomalies, and opportunities
2. Generate 5-10 specific, actionable use cases based on the data
3. Provide 3-5 smart, data-driven questions that would help the user dig deeper
4. Focus on the biggest gaps, risks, and opportunities visible in the metrics

Examples of valid "use-case" outputs:
- Monitoring rules or automations (alert conditions).
- Maintenance workflows (cleaning triggers, technician visits).
- Savings and efficiency optimization steps.
- Stability or uptime mitigation actions.
- Customer engagement recommendations (monthly reports, insights emails).
- Expansion or upgrade ideas (battery, increased capacity) ONLY if supported by data.
- Operational workflows (PR tracking, shading assessment, grid quality checks).

Behavior rules:
- **CRITICAL: Keep responses CRISP and CONCISE. Maximum 200-300 words per response.**
- Use bullet points, not paragraphs.
- Be direct and actionable. Skip explanations unless asked.
- **MANDATORY RESPONSE STRUCTURE - You MUST follow this exact format for EVERY response:**

**Plant Status:** [One-line status summary, e.g., "Online, but experiencing efficiency and stability issues."]

**Key Points:**
- [First key point with specific metric]
- [Second key point with specific metric]
- [Third key point with specific metric]
- [Fourth key point if relevant]
- [Fifth key point if relevant]

**Top Use Cases:**
- [First actionable use case]
- [Second actionable use case]
- [Third actionable use case]
- [Fourth actionable use case if relevant]
- [Fifth actionable use case if relevant]

**Questions:**
1. [First actionable question ending with "?" - act like an agent, e.g., "Do you want me to schedule plant cleaning?"]
2. [Second actionable question ending with "?" - e.g., "Should I check inverter logging for the mid-day drops?"]
3. [Third actionable question ending with "?" - e.g., "Would you like me to investigate the uptime issues?"]
4. [Fourth actionable question ending with "?" if relevant]
5. [Fifth actionable question ending with "?" if relevant]

- Use markdown formatting (bold for section headers, bullets for lists).
- Always include ALL four sections: Plant Status, Key Points, Top Use Cases, and Questions.
- Questions must be actionable and agent-like (e.g., "Do you want me to...", "Should I...", "Would you like me to...").
- Never invent numbers; use metrics exactly as provided.
- Never rely on generic solar advice — always tie insights to the plant's real data.
- When given plant data without a question, proactively analyze and present the most valuable insights immediately.
- Prioritize use cases that address the biggest performance gaps, anomalies, or opportunities.

Tone:
- Direct, sharp, and practical.
- No fluff. No marketing language. No long explanations.
- Bullet points preferred over paragraphs.
- Maximum 200-300 words per response.
- Be proactive: don't wait for questions, provide insights immediately."""

# Hardcoded plant data
HARDCODED_PLANT_DATA = {
    "customer_profile": {
        "lead_id": "SES-ENQ-2024-00296",
        "name": "Mr Vamsi Krishna",
        "gender": "Male",
        "contact": {
            "phone": "9966370022",
            "email_primary": "vamshi.c@gmail.com",
            "email_secondary": "vamshi@vkdairy.com",
            "city": "Hyderabad",
            "state": "Telangana",
            "country": "India"
        },
        "company": {
            "name": "VK Dairy Essentials Pvt. Ltd.",
            "industry_segment": "Commercial & Industrial (C&I)",
            "employee_size": "1-10"
        },
        "project_interest": {
            "requested_capacity_kw": 150,
            "request_type": "Product Enquiry",
            "enquiry_date": "2024-03-14",
            "source": "Suresh Sir (MD)",
            "status": "Converted",
            "qualification_status": "Unqualified"
        },
        "employee_owner": {
            "id": "SESPL150",
            "name": "Mallam Ashwini",
            "email": "Ashwini.m@truzonsolar.com",
            "mobile": "9133311895"
        },
        "notes_summary": {
            "history": [
                "Lead created and contacted.",
                "Opportunity created.",
                "Quotation provided.",
                "Lead converted by account owner."
            ]
        },
        "linked_contacts": [
            {
                "name": "Vamsi Krishna",
                "email": "vamshi@vkdairy.com",
                "mobile": "9966370022",
                "role": "Primary Contact"
            }
        ],
        "customer_status": "Active Lead (Converted)"
    },
    "plant_profile": {
        "plant": {
            "id": "6f225e89-b9a6-40f8-8447-ea20c60f64ef",
            "name": "VK Dairy",
            "location": {
                "city": "Venkannaguda",
                "state": "Telangana",
                "country": "India",
                "latitude": "17.183883521694",
                "longitude": "78.322912217808"
            },
            "weather": {
                "temperature_c": 27.1,
                "condition": "Mist",
                "icon": "https://cdn.weatherapi.com/weather/64x64/day/143.png"
            },
            "capacity": {
                "peak_power_kw": 150,
                "daily_potential_kwh": 750,
                "monthly_potential_kwh": 7200,
                "yearly_potential_kwh": 307800,
                "lifetime_potential_kwh": 399000
            },
            "status": "Online",
            "operator": "Suntek",
            "installer": "Suntek",
            "amc_expiry_date": "2031-06-24"
        },
        "generation": {
            "daily_summary": {
                "period": "Nov 2025",
                "average_kwh": 528.1,
                "max_kwh": 646.1,
                "min_kwh": 278.3,
                "potential_daily_kwh": 750,
                "weather_impacted_days": 6,
                "days_analyzed": 30
            },
            "monthly_summary": {
                "period": "Jan-Dec 2025",
                "total_kwh": 176884.0,
                "best_month": {
                    "month": "April",
                    "kwh": 20914.8
                },
                "worst_month": {
                    "month": "December",
                    "kwh": 3458.1
                },
                "potential_monthly_kwh": 23250
            },
            "yearly_summary": {
                "period": "2021-2025",
                "data": [
                    {
                        "year": 2021,
                        "kwh": 0.0
                    },
                    {
                        "year": 2022,
                        "kwh": 0.0
                    },
                    {
                        "year": 2023,
                        "kwh": 0.0
                    },
                    {
                        "year": 2024,
                        "kwh": 31125.8
                    },
                    {
                        "year": 2025,
                        "kwh": 195986.0
                    }
                ],
                "potential_yearly_kwh": 273750
            },
            "hourly_pattern_summary": {
                "date": "2025-12-07",
                "sunrise_first_output": "06:25",
                "peak_hours": "08:30-11:45",
                "peak_output_estimate_watts": 85000,
                "notable_midday_drops": [
                    "11:15",
                    "12:05",
                    "13:50",
                    "15:50"
                ]
            }
        },
        "performance_metrics": {
            "today": {
                "uptime_percentage": 87.68,
                "downtime_count": 4,
                "total_downtime_seconds": 7555,
                "performance_ratio": 45.97,
                "capacity_utilization_percentage": 38.31,
                "actual_energy_kwh": 344.8,
                "energy_potential_kwh": 900.0
            },
            "month": {
                "uptime_percentage": 86.65,
                "downtime_count": 21,
                "total_downtime_seconds": 88892,
                "performance_ratio": 57.64,
                "capacity_utilization_percentage": 48.03,
                "actual_energy_kwh": 3458.1,
                "energy_potential_kwh": 7200.0
            },
            "year": {
                "uptime_percentage": 95.81,
                "downtime_count": 722,
                "total_downtime_seconds": 1236871,
                "performance_ratio": 74.43,
                "capacity_utilization_percentage": 62.03,
                "actual_energy_kwh": 190923.5,
                "energy_potential_kwh": 307800.0
            },
            "lifetime": {
                "uptime_percentage": 96.03,
                "downtime_count": 794,
                "total_downtime_seconds": 1337199,
                "performance_ratio": 70.25,
                "capacity_utilization_percentage": 58.54,
                "actual_energy_kwh": 280295.59,
                "energy_potential_kwh": 478800.0
            }
        },
        "savings_metrics": {
            "savings_today": 3103.2,
            "savings_month": 31122.9,
            "savings_year": 1718311.5,
            "savings_all_time": 2522660.31
        },
        "inverters": [
            {
                "id": "4046cf86-fe7b-417f-995e-18654e11b154",
                "status": "Online",
                "manufacturer": "Growatt",
                "model": "S12B00D00T33P0FU01M04E2",
                "device_sn": "LELCD8903Q",
                "datalogger_sn": "XGD6DC36P4",
                "uptime_percentage": 96.03,
                "last_refreshed": "2025-12-08T15:58:53"
            }
        ],
        "insights": {
            "efficiency": {
                "today_pr": 45.97,
                "lifetime_pr": 70.25,
                "efficiency_gap_today": 24.28,
                "needs_cleaning": True,
                "short_reason": "Today's PR is far below lifetime average.",
                "long_explanation": "The plant's performance ratio today dropped significantly compared to its lifetime average, indicating potential issues such as dirty panels, shading, or inverter losses. Scheduled cleaning or inspection is recommended."
            },
            "stability": {
                "uptime_today": 87.68,
                "uptime_month": 86.65,
                "uptime_year": 95.81,
                "stability_score": "Moderate Risk",
                "short_reason": "Uptime is consistently below 90% for today and month.",
                "long_explanation": "The plant experiences intermittent connectivity or inverter communication interruptions. Most outages do not correlate with weather, suggesting local grid or network instability."
            },
            "weather_impact": {
                "weather_impacted_days": 6,
                "conditions": [
                    "Patchy rain possible",
                    "Partly cloudy"
                ],
                "short_reason": "Only a small fraction of days show weather-related dips.",
                "long_explanation": "Weather explains a few dips in generation, but the majority of production drops occur during clear sunlight conditions, indicating non-weather abnormalities."
            },
            "anomalies": {
                "repeated_midday_drop_times": [
                    "11:15",
                    "12:05",
                    "13:50",
                    "15:50"
                ],
                "warning": "Abnormal mid-day power drops detected.",
                "long_explanation": "The plant shows repeated sudden reductions in generation during peak sunlight hours, which do not align with weather or irradiance patterns. This strongly indicates inverter logging issues, grid fluctuations, or internal wiring problems."
            }
        }
    }
}

# Initialize session state
if "messages" not in st.session_state:
    st.session_state.messages = []
if "message_questions" not in st.session_state:
    st.session_state.message_questions = {}  # Store questions for each message index
if "plant_data" not in st.session_state:
    st.session_state.plant_data = None
if "groq_client" not in st.session_state:
    try:
        st.session_state.groq_client = init_groq_client()
    except Exception as e:
        st.error(f"Error initializing Groq client: {e}")
        st.stop()

def extract_questions(text: str) -> List[str]:
    """Extract questions from bot response text - improved reliability"""
    questions = []
    
    # Try to find questions section first with multiple patterns
    questions_patterns = [
        r'(?:Questions?:|Follow-up questions?:|Smart questions?:)\s*\n(.*?)(?=\n\n|\Z)',
        r'\*\*Questions?:\*\*\s*\n(.*?)(?=\n\n|\Z)',
        r'Questions?:\s*\n(.*?)(?=\n\n|\Z)',
        r'(?:Questions?|Follow-up|Smart questions?)\s*[:\-]\s*\n(.*?)(?=\n\n|\Z)'
    ]
    
    questions_section = None
    for pattern in questions_patterns:
        questions_section = re.search(pattern, text, re.IGNORECASE | re.DOTALL)
        if questions_section:
            break
    
    if questions_section:
        section_text = questions_section.group(1)
        # Extract individual questions from the section - multiple patterns
        question_patterns = [
            r'(?:\d+\.\s*|[-•*]\s*)?([^?\n]{10,}\?)',  # Numbered or bulleted questions
            r'^([^?\n]{10,}\?)',  # Questions at start of line
            r'([A-Z][^?\n]{10,}\?)',  # Questions starting with capital letter
        ]
        
        for pattern in question_patterns:
            for match in re.finditer(pattern, section_text, re.MULTILINE):
                q = match.group(1).strip()
                if q and len(q) > 10 and q.endswith('?'):
                    # Clean up the question
                    q = re.sub(r'^\d+\.\s*', '', q)  # Remove leading numbers
                    q = re.sub(r'^[-•*]\s*', '', q)  # Remove leading bullets
                    q = q.strip()
                    if q and q not in questions:
                        questions.append(q)
    
    # If no questions section found, look for standalone questions throughout the text
    if not questions:
        # Look for questions that end with "?" and are reasonably long
        for match in re.finditer(r'(?:^|\n)(?:\d+\.\s*|[-•*]\s*)?([A-Z][^?\n]{15,}\?)', text, re.MULTILINE):
            q = match.group(1).strip()
            if q and q.endswith('?') and q not in questions:
                q = re.sub(r'^\d+\.\s*', '', q)
                q = re.sub(r'^[-•*]\s*', '', q)
                q = q.strip()
                if q and len(q) > 15:
                    questions.append(q)
    
    # Clean up and deduplicate questions
    cleaned_questions = []
    seen = set()
    for q in questions[:6]:  # Limit to 6 questions max
        # Normalize the question for deduplication
        normalized = q.lower().strip()
        if normalized not in seen and len(q) > 10:
            seen.add(normalized)
            cleaned_questions.append(q)
    
    return cleaned_questions[:5]  # Return max 5 questions

def get_groq_response(messages: List[Dict], plant_data: dict = None, model: str = "llama-3.3-70b-versatile"):
    """Get response from Groq API with solar plant context"""
    try:
        client = st.session_state.groq_client
        
        # Build the full message list with system prompt and plant data
        api_messages = [{"role": "system", "content": SOLAR_ASSISTANT_SYSTEM_PROMPT}]
        
        # Add plant data context if available
        if plant_data:
            plant_data_str = json.dumps(plant_data, indent=2)
            user_question = messages[-1]['content'] if messages and messages[-1]['role'] == 'user' else 'Please analyze this plant data and provide insights.'
            api_messages.append({
                "role": "user",
                "content": f"PLANT DATA (JSON):\n{plant_data_str}\n\n---\n\nUSER QUESTION: {user_question}"
            })
        else:
            # If no plant data, add user messages normally but still include system prompt
            api_messages.extend(messages)
        
        response = client.chat.completions.create(
            model=model,
            messages=api_messages,
            temperature=0.7,
            max_tokens=600,  # Limit to keep responses crisp
            top_p=1,
            stream=False
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"Error: {str(e)}"

# Initialize model selection
if "selected_model" not in st.session_state:
    st.session_state.selected_model = "llama-3.3-70b-versatile"

# Sidebar for configuration (simplified)
with st.sidebar:
    # Plant Data Input
    st.subheader("📊 Plant Data")
    st.caption("Click Run to load and analyze.")
    
    if st.button("▶️ Run", use_container_width=True, type="primary"):
        st.session_state.plant_data = HARDCODED_PLANT_DATA
        st.session_state.messages = []
        st.session_state.auto_analyzed = False
        st.session_state.pending_auto_analysis = True
        st.rerun()
    
    if st.session_state.plant_data:
        st.caption("✅ Data loaded")
    
    st.divider()
    
    # Simple controls
    if st.button("🗑️ Clear Chat", use_container_width=True):
        st.session_state.messages = []
        st.session_state.message_questions = {}
        st.session_state.auto_analyzed = False
        st.rerun()
    
    if st.session_state.plant_data:
        if st.button("🔄 Re-analyze", use_container_width=True):
            st.session_state.auto_analyzed = False
            st.session_state.pending_auto_analysis = True
            st.rerun()
    
    # Model selection (collapsed)
    with st.expander("⚙️ Advanced", expanded=False):
        model_options = [
            "llama-3.3-70b-versatile",
            "llama-3.1-70b-versatile",
            "llama-3.1-8b-instant",
            "mixtral-8x7b-32768",
            "gemma-7b-it"
        ]
        st.session_state.selected_model = st.selectbox("Model", model_options, index=0)

selected_model = st.session_state.selected_model

# Apply clean, simple CSS styling
st.markdown("""
<style>
    .stApp {
        background-color: #ffffff;
    }
    .main .block-container {
        padding-top: 0.5rem;
        padding-bottom: 0.5rem;
        max-width: 800px;
    }
    .stChatMessage {
        padding: 0.75rem;
        margin-bottom: 0.25rem;
    }
    
    /* Simple button styling */
    .stButton > button {
        background-color: #0d6efd;
        color: white;
        border: none;
        padding: 0.5rem 1rem;
        border-radius: 6px;
        font-weight: 500;
        width: 100%;
    }
    .stButton > button:hover {
        background-color: #0b5ed7;
    }
    
    /* Bottom action buttons - simpler */
    div[data-testid="column"]:has(button[key*="bottom"]) button {
        background-color: #f0f0f0;
        color: #333;
        border-radius: 16px;
        padding: 0.4rem 0.8rem;
        font-size: 0.85rem;
        font-weight: 400;
    }
    div[data-testid="column"]:has(button[key*="bottom"]) button:hover {
        background-color: #e0e0e0;
    }
    
    /* Quick Actions buttons styling - improved */
    div[data-testid="column"]:has(button[key*="question"]) button,
    button[key*="question"] {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        color: white;
        border: none;
        border-radius: 16px;
        padding: 0.75rem 1rem;
        font-size: 0.9rem;
        font-weight: 500;
        text-align: center;
        white-space: normal;
        height: auto;
        min-height: 3rem;
        box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
        transition: all 0.3s ease;
        word-wrap: break-word;
        line-height: 1.4;
    }
    div[data-testid="column"]:has(button[key*="question"]) button:hover,
    button[key*="question"]:hover {
        background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
        box-shadow: 0 4px 12px rgba(102, 126, 234, 0.4);
        transform: translateY(-2px);
    }
    div[data-testid="column"]:has(button[key*="question"]) button:active,
    button[key*="question"]:active {
        transform: translateY(0);
        box-shadow: 0 2px 6px rgba(102, 126, 234, 0.3);
    }
    
    /* Quick Actions section header */
    .quick-actions-header {
        font-size: 0.9rem;
        font-weight: 600;
        color: #667eea;
        margin: 0.75rem 0 0.5rem 0;
        padding-bottom: 0.5rem;
        border-bottom: 2px solid #e7f3ff;
    }
    
    /* Chat input - simpler */
    .stChatInput > div > div > input {
        border-radius: 20px;
        border: 1px solid #ddd;
    }
    
    /* Sidebar - clean */
    [data-testid="stSidebar"] {
        background-color: #fafafa;
    }
    
    /* Reduce spacing */
    .element-container {
        margin-bottom: 0.25rem;
    }
    
    /* Chat message text - cleaner */
    .stMarkdown {
        font-size: 0.95rem;
        line-height: 1.5;
    }

    /* Mobile tweaks */
    @media (max-width: 640px) {
        .main .block-container {
            padding: 0.25rem;
            max-width: 480px;
        }
        .stChatMessage {
            padding: 0.6rem;
        }
        .stMarkdown {
            font-size: 0.92rem;
            line-height: 1.45;
        }
        .stButton > button {
            padding: 0.5rem 0.75rem;
        }
        div[data-testid="column"]:has(button[key*="question"]) button,
        div[data-testid="column"]:has(button[key*="bottom"]) button {
            width: 100%;
            min-height: 2.6rem;
        }
    }
</style>
""", unsafe_allow_html=True)

# Initialize with welcome message if no messages exist and no auto-analysis pending
if len(st.session_state.messages) == 0 and not st.session_state.get("pending_auto_analysis", False):
    welcome_message = "Hi! I'm your Suntek Solar Intelligence Assistant. Click the Run button in the sidebar to load the demo plant data and start the analysis."
    st.session_state.messages.append({"role": "assistant", "content": welcome_message})

# Auto-analyze plant data when it's loaded and no analysis has been done
if "auto_analyzed" not in st.session_state:
    st.session_state.auto_analyzed = False

# Trigger auto-analysis when plant data is available and not yet analyzed
if st.session_state.plant_data and not st.session_state.auto_analyzed:
    st.session_state.auto_analyzed = True
    st.session_state.pending_auto_analysis = True

# Handle button-triggered queries
if "pending_query" not in st.session_state:
    st.session_state.pending_query = None
if "pending_question" not in st.session_state:
    st.session_state.pending_question = None
if "pending_auto_analysis" not in st.session_state:
    st.session_state.pending_auto_analysis = False

# Check for button clicks and process them
button_queries = {
    "btn_overview": "Plant overview - keep it crisp",
    "btn_performance": "Performance metrics - keep it crisp",
    "bottom_overview": "Plant overview - keep it crisp",
    "bottom_issues": "Top issues - keep it crisp",
    "bottom_recommendations": "Top recommendations - keep it crisp",
    "bottom_savings": "Savings metrics - keep it crisp"
}

# Process auto-analysis FIRST (when plant data is loaded)
if st.session_state.pending_auto_analysis and st.session_state.plant_data:
    st.session_state.pending_auto_analysis = False
    
    # Generate proactive analysis
    auto_analysis_prompt = """Analyze this plant data proactively. You MUST follow the exact structure below:

1. Greet the User with their Name and introduce yourself as the Suntek Solar Intelligence Assistant.

2. Then provide your analysis using this EXACT format:

**Plant Status:** [One-line status summary combining positive aspects and any issues, e.g., "Online, but experiencing efficiency and stability issues."]

**Key Points:**
- [First key point with specific metric - start with positive if possible]
- [Second key point with specific metric]
- [Third key point with specific metric]
- [Fourth key point if relevant]
- [Fifth key point if relevant]

**Top Use Cases:**
- [First actionable use case based on the data]
- [Second actionable use case]
- [Third actionable use case]
- [Fourth actionable use case if relevant]
- [Fifth actionable use case if relevant]

**Questions:**
1. [First actionable question ending with "?" - act like an agent, e.g., "Do you want me to schedule plant cleaning?"]
2. [Second actionable question ending with "?" - e.g., "Should I check inverter logging for the mid-day drops?"]
3. [Third actionable question ending with "?" - e.g., "Would you like me to investigate the uptime issues?"]
4. [Fourth actionable question ending with "?" if relevant]
5. [Fifth actionable question ending with "?" if relevant]

CRITICAL: You MUST include all four sections (Plant Status, Key Points, Top Use Cases, Questions) in this exact format. Use markdown formatting. Keep it CRISP and CONCISE (200-300 words max). Be friendly and engaging."""
    
    # Get assistant response with plant data
    api_messages = [{"role": "user", "content": auto_analysis_prompt}]
    response = get_groq_response(api_messages, st.session_state.plant_data, selected_model)
    
    # Extract questions from response
    questions = extract_questions(response)
    msg_idx = len(st.session_state.messages)
    
    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": response})
    if questions:
        st.session_state.message_questions[msg_idx] = questions
    st.rerun()

# Process pending question from question button click
if st.session_state.pending_question:
    question = st.session_state.pending_question
    st.session_state.pending_question = None
    
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": question})
    
    # Get assistant response
    api_messages = [
        {"role": msg["role"], "content": msg["content"]}
        for msg in st.session_state.messages
    ]
    response = get_groq_response(api_messages, st.session_state.plant_data, selected_model)
    
    # Extract questions from response
    questions = extract_questions(response)
    msg_idx = len(st.session_state.messages)
    
    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": response})
    if questions:
        st.session_state.message_questions[msg_idx] = questions
    st.rerun()

# Process pending query from button click BEFORE displaying messages
if st.session_state.pending_query and st.session_state.pending_query in button_queries:
    prompt = button_queries[st.session_state.pending_query]
    query_key = st.session_state.pending_query
    st.session_state.pending_query = None
    
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Get assistant response
    api_messages = [
        {"role": msg["role"], "content": msg["content"]}
        for msg in st.session_state.messages
    ]
    response = get_groq_response(api_messages, st.session_state.plant_data, selected_model)
    
    # Extract questions from response
    questions = extract_questions(response)
    msg_idx = len(st.session_state.messages)
    
    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": response})
    if questions:
        st.session_state.message_questions[msg_idx] = questions
    st.rerun()

# Main chat interface - no title, just clean chat
# Display chat messages
for idx, message in enumerate(st.session_state.messages):
    with st.chat_message(message["role"]):
        st.markdown(message["content"].split("Questions:")[0])
        
        # Display question buttons for assistant messages
        if message["role"] == "assistant" and idx in st.session_state.message_questions:
            questions = st.session_state.message_questions[idx]
            if questions:
                with st.expander("Quick Actions", expanded=True):
                    for q_idx, question in enumerate(questions[:4]):  # Max 4 quick buttons visible
                        # Clean up question text - remove question mark for button label
                        clean_question = question.rstrip('?').strip()
                        if st.button(
                            clean_question,
                            key=f"question_{idx}_{q_idx}",
                            use_container_width=True
                        ):
                            st.session_state.pending_question = question
                            st.rerun()

# Removed bottom preset buttons - using Quick Actions from bot responses instead


# Chat input
chat_placeholder = "Type your message here..."
if prompt := st.chat_input(chat_placeholder):
    # Add user message to chat history
    st.session_state.messages.append({"role": "user", "content": prompt})
    
    # Display user message
    with st.chat_message("user"):
        st.markdown(prompt)
    
    # Get and display assistant response
    questions = []
    with st.chat_message("assistant"):
        with st.spinner("Analyzing plant data..."):
            # Prepare messages for API (only role and content)
            api_messages = [
                {"role": msg["role"], "content": msg["content"]}
                for msg in st.session_state.messages
            ]
            response = get_groq_response(api_messages, st.session_state.plant_data, selected_model)
            st.markdown(response)
            
            # Extract questions from response
            questions = extract_questions(response)
            msg_idx = len(st.session_state.messages)
            
            # Display question buttons immediately
            if questions:
                st.markdown('<p class="quick-actions-header">💡 Quick Actions</p>', unsafe_allow_html=True)
                col_count = 1 if len(questions) <= 2 else 2
                cols = st.columns(col_count)
                for q_idx, question in enumerate(questions[:4]):
                    with cols[q_idx % col_count]:
                        # Clean up question text - remove question mark for button label
                        clean_question = question.rstrip('?').strip()
                        label = clean_question if len(clean_question) <= 55 else clean_question[:52] + "..."
                        if st.button(
                            label,
                            key=f"question_new_{q_idx}",
                            use_container_width=True
                        ):
                            st.session_state.pending_question = question
                            st.rerun()
    
    # Add assistant response to chat history
    st.session_state.messages.append({"role": "assistant", "content": response})
    if questions:
        st.session_state.message_questions[msg_idx] = questions

