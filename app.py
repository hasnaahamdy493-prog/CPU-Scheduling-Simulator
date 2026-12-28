import streamlit as st
import pandas as pd
import plotly.graph_objects as go

from cpu_scheduling import (
    fcfs, sjf, srtf, round_robin,
    priority_non_preemptive,
    priority_preemptive,
    priority_round_robin
)

# =====================================================
# PAGE CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="CPU Scheduling Simulator",
    page_icon="⚙️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =====================================================
# CUSTOM DESIGN
# =====================================================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

.stApp {
    background: linear-gradient(135deg, #0b1120 0%, #111827 55%, #172033 100%);
    color: #e5e7eb;
}

section[data-testid="stSidebar"] {
    background: #111827;
    border-right: 1px solid #263449;
}

section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3 {
    color: #fbbf24;
}

h1 {
    color: #f8fafc !important;
    font-weight: 800 !important;
}

h2, h3 {
    color: #fbbf24 !important;
    font-weight: 700 !important;
}

p, label, span {
    color: #d1d5db;
}

div[data-testid="stMetric"] {
    background: linear-gradient(145deg, #1e293b, #172033);
    border: 1px solid #334155;
    padding: 18px;
    border-radius: 14px;
}

div[data-testid="stMetricLabel"] {
    color: #94a3b8 !important;
}

div[data-testid="stMetricValue"] {
    color: #fbbf24 !important;
    font-weight: 800;
}

div.stButton > button {
    background: linear-gradient(90deg, #2563eb, #3b82f6);
    color: white;
    border: none;
    border-radius: 10px;
    padding: 10px 22px;
    font-weight: 700;
    transition: 0.2s;
}

div.stButton > button:hover {
    background: linear-gradient(90deg, #1d4ed8, #2563eb);
    border: none;
    transform: translateY(-2px);
}

div[data-testid="stDataFrame"] {
    border: 1px solid #334155;
    border-radius: 12px;
    overflow: hidden;
}

div[data-testid="stTabs"] button {
    color: #cbd5e1;
    font-weight: 600;
}

div[data-testid="stTabs"] button[aria-selected="true"] {
    color: #fbbf24;
    border-bottom-color: #fbbf24;
}

hr {
    border-color: #334155;
}

.hero {
    background: linear-gradient(120deg, #172554, #1e3a5f, #164e63);
    padding: 28px;
    border-radius: 18px;
    border: 1px solid #365579;
    margin-bottom: 25px;
}

.hero-title {
    font-size: 34px;
    font-weight: 800;
    color: #ffffff;
    margin-bottom: 8px;
}

.hero-subtitle {
    font-size: 15px;
    color: #cbd5e1;
}

.section-card {
    background: #172033;
    border: 1px solid #334155;
    border-radius: 14px;
    padding: 18px;
    margin-bottom: 15px;
}

.small-note {
    color: #94a3b8;
    font-size: 13px;
}

</style>
""", unsafe_allow_html=True)


# =====================================================
# HEADER
# =====================================================

st.markdown("""
<div class="hero">
    <div class="hero-title">⚙️ CPU Scheduling Simulator</div>
    <div class="hero-subtitle">
        Operating Systems Project | Interactive Simulation |
        Performance Analysis | Algorithm Comparison
    </div>
</div>
""", unsafe_allow_html=True)


# =====================================================
# ALGORITHMS
# =====================================================

ALGORITHMS = {
    "FCFS": lambda p, q: fcfs(p),

    "Non-Preemptive SJF": lambda p, q: sjf(p),

    "Preemptive SJF (SRTF)": lambda p, q: srtf(p),

    "Round Robin": lambda p, q: round_robin(p, q),

    "Non-Preemptive Priority":
        lambda p, q: priority_non_preemptive(p),

    "Preemptive Priority":
        lambda p, q: priority_preemptive(p),

    "Priority with Round Robin":
        lambda p, q: priority_round_robin(p, q)
}


ALGORITHM_INFO = {
    "FCFS": "First Come First Served: processes execute in order of arrival. It is non-preemptive.",

    "Non-Preemptive SJF": "Shortest Job First: the process with the smallest burst time executes first. It is non-preemptive.",

    "Preemptive SJF (SRTF)": "Shortest Remaining Time First: the process with the smallest remaining execution time gets the CPU.",

    "Round Robin": "Each process receives a fixed time quantum. If it is not finished, it returns to the ready queue.",

    "Non-Preemptive Priority": "The process with the highest priority executes first. A smaller priority number means higher priority.",

    "Preemptive Priority": "A newly arrived process with a higher priority can interrupt the currently running process.",

    "Priority with Round Robin": "Priority determines which group executes first. Round Robin is used between processes with the same priority."
}


# =====================================================
# PERFORMANCE METRICS
# =====================================================

def performance_metrics(results, timeline):

    if not results or not timeline:
        return {
            "CPU Utilization (%)": 0,
            "Throughput": 0,
            "Context Switches": 0
        }

    start_time = min(x["start"] for x in timeline)
    end_time = max(x["end"] for x in timeline)

    total_time = end_time - start_time

    busy_time = sum(
        x["end"] - x["start"]
        for x in timeline
        if x["pid"] != "IDLE"
    )

    context_switches = 0
    previous = None

    for item in timeline:

        pid = item["pid"]

        if pid == "IDLE":
            previous = None
            continue

        if previous is not None and previous != pid:
            context_switches += 1

        previous = pid

    return {
        "CPU Utilization (%)":
            busy_time / total_time * 100 if total_time > 0 else 0,

        "Throughput":
            len(results) / total_time if total_time > 0 else 0,

        "Context Switches": context_switches
    }


# =====================================================
# GANTT CHART
# =====================================================

def show_gantt(timeline, title="CPU Execution Timeline"):

    if not timeline:
        st.warning("No execution timeline available.")
        return

    fig = go.Figure()

    process_ids = list(dict.fromkeys(
        item["pid"] for item in timeline
    ))

    palette = [
        "#3B82F6",
        "#10B981",
        "#F59E0B",
        "#8B5CF6",
        "#EC4899",
        "#06B6D4",
        "#F97316",
        "#A3E635"
    ]

    colors = {
        pid: palette[i % len(palette)]
        for i, pid in enumerate(
            p for p in process_ids if p != "IDLE"
        )
    }

    colors["IDLE"] = "#64748B"

    for pid in process_ids:

        segments = [
            item for item in timeline
            if item["pid"] == pid
        ]

        fig.add_trace(go.Bar(
            x=[
                item["end"] - item["start"]
                for item in segments
            ],
            y=[pid] * len(segments),
            base=[
                item["start"]
                for item in segments
            ],
            name=pid,
            orientation="h",
            marker=dict(
                color=colors[pid],
                line=dict(color="#0f172a", width=1)
            ),
            text=[
                f"{pid}<br>{item['start']} - {item['end']}"
                for item in segments
            ],
            textposition="inside",
            hovertemplate=(
                "Process: %{y}<br>"
                "Duration: %{x}<br>"
                "Start: %{base}<extra></extra>"
            )
        ))

    fig.update_layout(
        title=dict(
            text=title,
            font=dict(color="#f8fafc", size=20)
        ),
        xaxis_title="Time",
        yaxis_title="Process",
        barmode="overlay",
        yaxis=dict(
            autorange="reversed",
            color="#cbd5e1"
        ),
        xaxis=dict(color="#cbd5e1"),
        paper_bgcolor="#172033",
        plot_bgcolor="#172033",
        font=dict(color="#e2e8f0"),
        legend=dict(font=dict(color="#e2e8f0")),
        height=380,
        margin=dict(l=30, r=30, t=60, b=40)
    )

    st.plotly_chart(
        fig,
        use_container_width=True
    )


# =====================================================
# EXECUTION TIMELINE
# =====================================================

def show_execution_timeline(timeline):

    if not timeline:
        st.warning("No timeline data.")
        return

    df = pd.DataFrame(timeline)

    for column in ["Remaining Before", "Remaining Time"]:
        if column not in df.columns:
            df[column] = "-"

    columns = [
        "pid",
        "start",
        "end",
        "Remaining Before",
        "Remaining Time"
    ]

    st.dataframe(
        df[columns].rename(columns={
            "pid": "Process",
            "start": "Start Time",
            "end": "End Time"
        }),
        use_container_width=True,
        hide_index=True
    )


# =====================================================
# CORRECTNESS CHECK
# =====================================================

def correctness_check(processes, results, timeline):

    checks = []

    # Support either PID or pid in the results
    result_map = {}

    for result in results:
        pid = result.get("PID", result.get("pid"))
        if pid is not None:
            result_map[pid] = result

    expected_pids = {p["pid"] for p in processes}

    # 1. All processes completed
    all_completed = (
        len(results) == len(processes)
        and set(result_map.keys()) == expected_pids
    )

    checks.append((
        "All processes completed",
        all_completed
    ))

    if not all_completed:
        return checks

    # 2. Completion Time matches the last execution end
    completion_valid = True

    for process in processes:

        pid = process["pid"]

        process_segments = [
            item for item in timeline
            if item["pid"] == pid
        ]

        if not process_segments:
            completion_valid = False
            continue

        expected_completion = max(
            item["end"] for item in process_segments
        )

        actual_completion = result_map[pid]["Completion Time"]

        if actual_completion != expected_completion:
            completion_valid = False

    checks.append((
        "Completion Time calculation",
        completion_valid
    ))

    # 3. Turnaround Time = CT - AT
    turnaround_valid = all(
        result_map[p["pid"]]["Turnaround Time"]
        == result_map[p["pid"]]["Completion Time"] - p["arrival"]
        for p in processes
    )

    checks.append((
        "Turnaround Time calculation",
        turnaround_valid
    ))

    # 4. Waiting Time = TAT - BT
    waiting_valid = all(
        result_map[p["pid"]]["Waiting Time"]
        == result_map[p["pid"]]["Turnaround Time"] - p["burst"]
        for p in processes
    )

    checks.append((
        "Waiting Time calculation",
        waiting_valid
    ))

    # 5. Response Time = First Start - Arrival
    response_valid = True

    for process in processes:

        pid = process["pid"]

        process_segments = [
            item for item in timeline
            if item["pid"] == pid
        ]

        first_start = min(
            item["start"] for item in process_segments
        )

        expected_response = first_start - process["arrival"]

        actual_response = result_map[pid]["Response Time"]

        if actual_response != expected_response:
            response_valid = False

    checks.append((
        "Response Time calculation",
        response_valid
    ))

    # 6. Executed time = Burst Time
    executed_valid = True

    for process in processes:

        executed_time = sum(
            item["end"] - item["start"]
            for item in timeline
            if item["pid"] == process["pid"]
        )

        if executed_time != process["burst"]:
            executed_valid = False

    checks.append((
        "Executed time matches Burst Time",
        executed_valid
    ))

    # 7. Valid intervals
    timeline_valid = all(
        item["end"] > item["start"]
        for item in timeline
    )

    checks.append((
        "Valid execution intervals",
        timeline_valid
    ))

    return checks


# =====================================================
# SIDEBAR
# =====================================================

st.sidebar.markdown("## ⚙️ Simulation Settings")

algorithm = st.sidebar.selectbox(
    "Select Scheduling Algorithm",
    list(ALGORITHMS.keys())
)

st.sidebar.markdown("---")

st.sidebar.markdown("### Algorithm Description")

st.sidebar.info(ALGORITHM_INFO[algorithm])

number_of_processes = st.sidebar.number_input(
    "Number of Processes",
    min_value=1,
    max_value=20,
    value=3,
    step=1
)

quantum = 2

if algorithm in [
    "Round Robin",
    "Priority with Round Robin"
]:

    quantum = st.sidebar.number_input(
        "Time Quantum",
        min_value=1,
        max_value=20,
        value=2,
        step=1
    )

st.sidebar.markdown("---")

st.sidebar.caption(
    "Operating Systems Project | CPU Scheduling"
)


# =====================================================
# 1. PROCESSES
# =====================================================

st.header("1. Process Configuration")

st.write(
    "Enter process information or load a predefined example."
)

# Predefined examples
LECTURE_EXAMPLES = {
    "Custom Input": None,

    "Example 1 - FCFS Convoy Effect": [
        {"pid": "P1", "arrival": 0, "burst": 24, "priority": 2},
        {"pid": "P2", "arrival": 0, "burst": 3, "priority": 1},
        {"pid": "P3", "arrival": 0, "burst": 3, "priority": 3}
    ],

    "Example 2 - Different Arrival Times": [
        {"pid": "P1", "arrival": 0, "burst": 7, "priority": 2},
        {"pid": "P2", "arrival": 2, "burst": 4, "priority": 1},
        {"pid": "P3", "arrival": 4, "burst": 1, "priority": 3}
    ],

    "Example 3 - Priority Scheduling": [
        {"pid": "P1", "arrival": 0, "burst": 6, "priority": 3},
        {"pid": "P2", "arrival": 1, "burst": 4, "priority": 1},
        {"pid": "P3", "arrival": 2, "burst": 5, "priority": 2}
    ],

    "Example 4 - Round Robin": [
        {"pid": "P1", "arrival": 0, "burst": 5, "priority": 1},
        {"pid": "P2", "arrival": 1, "burst": 4, "priority": 2},
        {"pid": "P3", "arrival": 2, "burst": 2, "priority": 3}
    ]
}

selected_example = st.selectbox(
    "Load a Lecture Example",
    list(LECTURE_EXAMPLES.keys())
)

if st.button("Load Example"):

    example = LECTURE_EXAMPLES[selected_example]

    if example is not None:

        st.session_state["loaded_processes"] = example

        st.success(
            f"{selected_example} loaded. "
            "Adjust the number of processes if needed."
        )

        st.rerun()

loaded_processes = st.session_state.get(
    "loaded_processes",
    []
)

processes = []

process_columns = st.columns(2)

for i in range(int(number_of_processes)):

    default_process = (
        loaded_processes[i]
        if i < len(loaded_processes)
        else {
            "arrival": 0,
            "burst": 5,
            "priority": 1
        }
    )

    with process_columns[i % 2]:

        with st.container(border=True):

            st.markdown(f"### 🔹 Process P{i + 1}")

            c1, c2, c3 = st.columns(3)

            with c1:
                arrival = st.number_input(
                    "Arrival",
                    min_value=0,
                    value=int(default_process["arrival"]),
                    key=f"arrival_{i}"
                )

            with c2:
                burst = st.number_input(
                    "Burst",
                    min_value=1,
                    value=int(default_process["burst"]),
                    key=f"burst_{i}"
                )

            with c3:
                priority = st.number_input(
                    "Priority",
                    min_value=1,
                    value=int(default_process["priority"]),
                    key=f"priority_{i}"
                )

            processes.append({
                "pid": f"P{i + 1}",
                "arrival": arrival,
                "burst": burst,
                "priority": priority
            })


process_df = pd.DataFrame(processes).rename(columns={
    "pid": "Process",
    "arrival": "Arrival Time",
    "burst": "Burst Time",
    "priority": "Priority"
})

st.markdown("### Process Summary")

st.dataframe(
    process_df,
    use_container_width=True,
    hide_index=True
)

st.caption(
    "Priority rule: smaller number = higher priority."
)


# =====================================================
# 2. RUN SIMULATION
# =====================================================

st.divider()

st.header("2. Run Simulation")

st.write(f"**Selected Algorithm:** {algorithm}")

if algorithm in [
    "Round Robin",
    "Priority with Round Robin"
]:
    st.write(f"**Time Quantum:** {quantum}")

if st.button(
    "▶ Run Simulation",
    type="primary",
    use_container_width=True
):

    try:

        results, timeline, averages = ALGORITHMS[algorithm](
            processes, quantum
        )

        metrics = performance_metrics(
            results, timeline
        )

        st.session_state["simulation"] = {
            "algorithm": algorithm,
            "processes": processes,
            "results": results,
            "timeline": timeline,
            "averages": averages,
            "metrics": metrics
        }

        st.session_state["comparison"] = None

    except (ValueError, KeyError, ZeroDivisionError) as error:

        st.error(f"Simulation Error: {error}")


# =====================================================
# DISPLAY SIMULATION
# =====================================================

if "simulation" in st.session_state:

    data = st.session_state["simulation"]

    st.divider()

    st.success(
        f"Simulation completed successfully using "
        f"{data['algorithm']}!"
    )

    # -------------------------------------------------
    # OUTPUT TABS
    # -------------------------------------------------

    tab1, tab2, tab3, tab4 = st.tabs([
        "📊 Gantt Chart",
        "📋 Results",
        "📈 Performance",
        "🔍 Correctness"
    ])

    # -------------------------------------------------
    # TAB 1 - GANTT
    # -------------------------------------------------

    with tab1:

        st.subheader("3. CPU Gantt Chart")

        show_gantt(data["timeline"])

        st.markdown("### Step-by-Step Execution")

        timeline = data["timeline"]

        st.write(
            "Move the slider to see how the CPU timeline "
            "develops one execution segment at a time."
        )

        step_number = st.slider(
            "Execution Step",
            min_value=1,
            max_value=len(timeline),
            value=len(timeline),
            key="execution_step"
        )

        visible_timeline = timeline[:step_number]

        st.metric(
            "Visible Execution Segments",
            f"{step_number} / {len(timeline)}"
        )

        show_gantt(
            visible_timeline,
            title="Step-by-Step CPU Execution"
        )

        current_step = timeline[step_number - 1]

        st.info(
            f"Step {step_number}: "
            f"{current_step['pid']} executes from "
            f"{current_step['start']} to {current_step['end']}."
        )

        st.subheader("Execution Timeline Details")

        show_execution_timeline(visible_timeline)

    # -------------------------------------------------
    # TAB 2 - RESULTS
    # -------------------------------------------------

    with tab2:

        st.subheader("4. Process Results")

        results_df = pd.DataFrame(data["results"])

        st.dataframe(
            results_df,
            use_container_width=True,
            hide_index=True
        )

        st.markdown("### Average Values")

        avg = data["averages"]

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "Average Waiting Time",
            f"{avg['Average Waiting Time']:.2f}"
        )

        c2.metric(
            "Average Turnaround Time",
            f"{avg['Average Turnaround Time']:.2f}"
        )

        c3.metric(
            "Average Response Time",
            f"{avg['Average Response Time']:.2f}"
        )

        st.download_button(
            "⬇ Download Results CSV",
            data=results_df.to_csv(index=False).encode("utf-8"),
            file_name="cpu_scheduling_results.csv",
            mime="text/csv"
        )

    # -------------------------------------------------
    # TAB 3 - PERFORMANCE
    # -------------------------------------------------

    with tab3:

        st.subheader("5. Scheduling Criteria")

        metrics = data["metrics"]

        c1, c2, c3 = st.columns(3)

        c1.metric(
            "CPU Utilization",
            f"{metrics['CPU Utilization (%)']:.2f}%"
        )

        c2.metric(
            "Throughput",
            f"{metrics['Throughput']:.3f}"
        )

        c3.metric(
            "Context Switches",
            metrics["Context Switches"]
        )

        c4, c5, c6 = st.columns(3)

        c4.metric(
            "Average Waiting",
            f"{avg['Average Waiting Time']:.2f}"
        )

        c5.metric(
            "Average Turnaround",
            f"{avg['Average Turnaround Time']:.2f}"
        )

        c6.metric(
            "Average Response",
            f"{avg['Average Response Time']:.2f}"
        )

        st.markdown("### What do these metrics mean?")

        with st.expander("CPU Utilization"):
            st.write(
                "The percentage of total time during which "
                "the CPU is busy executing processes."
            )

        with st.expander("Throughput"):
            st.write(
                "The number of processes completed per unit of time."
            )

        with st.expander("Context Switches"):
            st.write(
                "The number of transitions between different "
                "processes in the execution timeline. "
                "Transitions involving IDLE are not counted."
            )

        with st.expander("Waiting Time"):
            st.write(
                "The total time a process spends waiting in the ready queue."
            )

        with st.expander("Turnaround Time"):
            st.write(
                "The total time from process arrival until completion."
            )

        with st.expander("Response Time"):
            st.write(
                "The time from process arrival until its first CPU execution."
            )

    # -------------------------------------------------
    # TAB 4 - CORRECTNESS
    # -------------------------------------------------

    with tab4:

        st.subheader("9. Correctness Check")

        checks = correctness_check(
            data["processes"],
            data["results"],
            data["timeline"]
        )

        passed_count = sum(
            1 for _, passed in checks if passed
        )

        total_checks = len(checks)

        c1, c2 = st.columns(2)

        c1.metric(
            "Passed Checks",
            f"{passed_count} / {total_checks}"
        )

        c2.metric(
            "Failed Checks",
            total_checks - passed_count
        )

        for check_name, passed in checks:

            if passed:
                st.success(f"✓ PASS: {check_name}")
            else:
                st.error(f"✗ FAIL: {check_name}")

        if all(passed for _, passed in checks):
            st.success("All correctness checks passed!")


# =====================================================
# 6. COMPARE ALL ALGORITHMS
# =====================================================

st.divider()

st.header("6. Compare All Algorithms")

st.write(
    "Run all seven algorithms using the same process information "
    "to compare their performance."
)

if st.button(
    "📊 Compare All Algorithms",
    use_container_width=True
):

    try:

        comparison = []

        for name, function in ALGORITHMS.items():

            result, timeline, averages = function(
                processes, quantum
            )

            metrics = performance_metrics(
                result, timeline
            )

            comparison.append({
                "Algorithm": name,

                "Average Waiting Time": round(
                    averages["Average Waiting Time"], 2
                ),

                "Average Turnaround Time": round(
                    averages["Average Turnaround Time"], 2
                ),

                "Average Response Time": round(
                    averages["Average Response Time"], 2
                ),

                "CPU Utilization (%)": round(
                    metrics["CPU Utilization (%)"], 2
                ),

                "Throughput": round(
                    metrics["Throughput"], 3
                ),

                "Context Switches": metrics["Context Switches"]
            })

        st.session_state["comparison"] = pd.DataFrame(comparison)

    except (ValueError, KeyError, ZeroDivisionError) as error:

        st.error(f"Comparison Error: {error}")


if st.session_state.get("comparison") is not None:

    comparison_df = st.session_state["comparison"]

    st.subheader("Algorithm Comparison Table")

    st.dataframe(
        comparison_df,
        use_container_width=True,
        hide_index=True
    )

    st.subheader("Average Waiting Time Comparison")

    chart = go.Figure()

    chart.add_trace(go.Bar(
        x=comparison_df["Algorithm"],
        y=comparison_df["Average Waiting Time"],
        text=comparison_df["Average Waiting Time"],
        textposition="auto",
        marker_color=[
            "#3B82F6",
            "#10B981",
            "#F59E0B",
            "#8B5CF6",
            "#EC4899",
            "#06B6D4",
            "#F97316"
        ]
    ))

    chart.update_layout(
        paper_bgcolor="#172033",
        plot_bgcolor="#172033",
        font=dict(color="#e2e8f0"),
        xaxis_title="Scheduling Algorithm",
        yaxis_title="Average Waiting Time",
        height=450
    )

    st.plotly_chart(
        chart,
        use_container_width=True
    )


# =====================================================
# 7. STARVATION & AGING
# =====================================================

st.divider()

st.header("7. Starvation & Aging")

st.markdown("""
<div class="section-card">
<b style="color:#fbbf24;">Starvation</b><br>
A process may wait for a very long time when higher-priority
processes continuously get CPU time.

<br><br>

<b style="color:#10b981;">Aging</b><br>
A technique that gradually improves the priority of waiting
processes to help prevent starvation.
</div>
""", unsafe_allow_html=True)

st.info(
    "Smaller priority numbers mean higher priority."
)

c1, c2, c3 = st.columns(3)

with c1:
    initial_priority = st.number_input(
        "Initial Priority",
        min_value=1,
        max_value=20,
        value=10,
        key="initial_priority"
    )

with c2:
    aging_wait = st.slider(
        "Waiting Time",
        min_value=0,
        max_value=30,
        value=10,
        key="aging_wait"
    )

with c3:
    aging_interval = st.slider(
        "Aging Interval",
        min_value=1,
        max_value=10,
        value=5,
        key="aging_interval"
    )

improvement = aging_wait // aging_interval

effective_priority = max(
    1,
    initial_priority - improvement
)

c1, c2, c3 = st.columns(3)

c1.metric(
    "Initial Priority",
    initial_priority
)

c2.metric(
    "Priority Improvement",
    improvement
)

c3.metric(
    "Priority After Aging",
    effective_priority
)

st.progress(
    min(
        1.0,
        (initial_priority - effective_priority)
        / max(initial_priority - 1, 1)
    )
)

st.caption(
    "This is an illustrative Aging demonstration. "
    "It is separate from the seven scheduling algorithms."
)


# =====================================================
# 8. CONVOY EFFECT
# =====================================================

st.divider()

st.header("8. Convoy Effect - FCFS")

st.markdown("""
The Convoy Effect happens when short processes wait behind
a long process in FCFS scheduling.
""")

st.write(
    "The following two cases use the same burst times "
    "but a different process order."
)

convoy_case_1 = [
    {"pid": "P1", "arrival": 0, "burst": 24},
    {"pid": "P2", "arrival": 0, "burst": 3},
    {"pid": "P3", "arrival": 0, "burst": 3}
]

convoy_case_2 = [
    {"pid": "P2", "arrival": 0, "burst": 3},
    {"pid": "P3", "arrival": 0, "burst": 3},
    {"pid": "P1", "arrival": 0, "burst": 24}
]

fcfs_case_1, timeline_case_1, avg_case_1 = fcfs(
    convoy_case_1
)

fcfs_case_2, timeline_case_2, avg_case_2 = fcfs(
    convoy_case_2
)

convoy_df = pd.DataFrame([
    {
        "Case": "P1 → P2 → P3",
        "Average Waiting Time":
            round(avg_case_1["Average Waiting Time"], 2)
    },
    {
        "Case": "P2 → P3 → P1",
        "Average Waiting Time":
            round(avg_case_2["Average Waiting Time"], 2)
    }
])

st.dataframe(
    convoy_df,
    use_container_width=True,
    hide_index=True
)

c1, c2 = st.columns(2)

with c1:

    st.metric(
        "Case 1: P1 → P2 → P3",
        f"{avg_case_1['Average Waiting Time']:.2f}"
    )

    show_gantt(
        timeline_case_1,
        "FCFS - Long Process First"
    )

with c2:

    st.metric(
        "Case 2: P2 → P3 → P1",
        f"{avg_case_2['Average Waiting Time']:.2f}"
    )

    show_gantt(
        timeline_case_2,
        "FCFS - Short Processes First"
    )

st.info(
    "Case 1 average waiting time = 17. "
    "Case 2 average waiting time = 3. "
    "Changing the execution order significantly changes "
    "the average waiting time."
)


# =====================================================
# FOOTER
# =====================================================

st.divider()

st.markdown("""
<div style="text-align:center; padding:20px; color:#94a3b8;">
    <b style="color:#fbbf24;">CPU Scheduling Simulator</b><br>
    Operating Systems Project<br>
    FCFS | SJF | SRTF | RR | Priority | Priority RR
</div>
""", unsafe_allow_html=True)