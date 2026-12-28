# 💻 CPU Scheduling Simulator

An Interactive CPU Scheduling Simulator built using **Python and Streamlit** as an Operating Systems Final Project.

## 📌 Overview

CPU Scheduling Simulator is an interactive web application designed to simulate, visualize, and compare different CPU Scheduling Algorithms.

The application allows users to configure processes, visualize execution through interactive Gantt Charts, calculate performance metrics, and compare scheduling algorithms to understand how different CPU scheduling strategies affect system performance.

## 🎯 Project Objectives

- Understand CPU Scheduling concepts through practical implementation.
- Compare Preemptive and Non-Preemptive scheduling algorithms.
- Visualize process execution using interactive Gantt Charts.
- Calculate scheduling performance metrics.
- Analyze the differences between various scheduling strategies.

## 🧠 Core OS Concepts

The project demonstrates several fundamental Operating Systems concepts:

- **CPU Scheduling:** Selecting a process from the ready queue to execute on the CPU.
- **Preemptive Scheduling:** Allowing the operating system to interrupt a running process.
- **Non-Preemptive Scheduling:** Allowing a process to continue until it finishes or blocks.
- **Context Switching:** Switching the CPU from one process to another.
- **Starvation:** A situation where a process waits indefinitely because other processes keep getting selected.
- **Aging:** Increasing the priority of waiting processes to reduce starvation.
- **Convoy Effect:** A situation where short processes wait behind a long process.

## ⚙️ Supported Scheduling Algorithms

The simulator implements seven CPU Scheduling Algorithms:

1. **FCFS** – First Come First Served
2. **SJF** – Shortest Job First (Non-Preemptive)
3. **SRTF** – Shortest Remaining Time First (Preemptive)
4. **Round Robin (RR)**
5. **Priority Scheduling (Non-Preemptive)**
6. **Priority Scheduling (Preemptive)**
7. **Priority Round Robin**

## 📊 Performance Metrics & Formulas

The simulator calculates the following performance metrics:

| Metric | Formula | Description |
|---|---|---|
| Completion Time (CT) | Time when process finishes | The time at which a process completes execution. |
| Turnaround Time (TAT) | CT - AT | Total time spent in the system. |
| Waiting Time (WT) | TAT - BT | Total time spent waiting in the ready queue. |
| Response Time (RT) | First Start Time - AT | Time until the process first gets the CPU. |
| Average Waiting Time | ΣWT / Number of Processes | Average waiting time of all processes. |
| Average Turnaround Time | ΣTAT / Number of Processes | Average turnaround time of all processes. |
| Average Response Time | ΣRT / Number of Processes | Average response time of all processes. |

Where:
- AT = Arrival Time
- BT = Burst Time
- CT = Completion Time

## 🧪 Verified Test Cases

The following test cases illustrate the scheduling behavior and performance calculations using the implemented algorithms.

### Test Case 1: Standard Comparison Workload

**Input Processes:**

| Process | Arrival Time | Burst Time | Priority |
|---|---:|---:|---:|
| P1 | 0 | 5 | 2 |
| P2 | 1 | 3 | 1 |
| P3 | 2 | 4 | 2 |
| P4 | 3 | 2 | 1 |

**Time Quantum:** 2

**Performance Results:**

| Algorithm | Avg WT | Avg TAT | Avg RT | Context Switches | CPU Utilization |
|---|---:|---:|---:|---:|---:|
| FCFS | 4.75 | 8.25 | 4.75 | 3 | 100% |
| SJF | 4.00 | 7.50 | 4.00 | 3 | 100% |
| SRTF | 3.50 | 7.00 | 2.25 | 4 | 100% |
| Round Robin | 7.00 | 10.50 | 2.00 | 7 | 100% |
| Priority (Non-Preemptive) | 4.25 | 7.75 | 4.25 | 3 | 100% |
| Priority (Preemptive) | 3.50 | 7.00 | 2.25 | 4 | 100% |
| Priority Round Robin | 4.25 | 7.75 | 1.50 | 7 | 100% |

### Test Case 2: FCFS vs SRTF Verification

**Input Processes:**

| Process | Arrival Time | Burst Time | Priority |
|---|---:|---:|---:|
| P1 | 0 | 7 | 2 |
| P2 | 2 | 4 | 1 |
| P3 | 4 | 1 | 3 |
| P4 | 5 | 4 | 2 |

**FCFS Gantt Chart:**

`P1 (0–7) → P2 (7–11) → P3 (11–12) → P4 (12–16)`

**SRTF Gantt Chart:**

`P1 (0–2) → P2 (2–4) → P3 (4–5) → P2 (5–7) → P4 (7–11) → P1 (11–16)`

**Performance Results:**

| Algorithm | Avg WT | Avg TAT | Avg RT | Context Switches | CPU Utilization |
|---|---:|---:|---:|---:|---:|
| FCFS | 4.75 | 8.75 | 4.75 | 3 | 100% |
| SRTF | 3.00 | 7.00 | 0.50 | 5 | 100% |

*Note: The results above were calculated based on the scheduling logic and test inputs. They should be confirmed by running the application before being presented as runtime-verified results.*

## ✨ Key Features

- Interactive web interface built with Streamlit.
- Custom process configuration.
- Support for Arrival Time, Burst Time, and Priority.
- Step-by-step Gantt Chart visualization.
- Detailed process performance results.
- Comparison of all seven scheduling algorithms.
- Interactive performance analysis.
- Starvation and Aging demonstration.
- Convoy Effect demonstration.

## 🛠️ Technologies Used

- Python
- Streamlit
- Pandas
- Plotly

## 🚀 Installation & Usage

### 1. Clone the repository

```bash
git clone https://github.com/hasnaahamdy493-prog/CPU-Scheduling-Simulator.git
```

### 2. Navigate to the project directory

```bash
cd CPU-Scheduling-Simulator
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Run the application

```bash
streamlit run app.py
```

## 📁 Project Structure

```text
CPU-Scheduling-Simulator/
│
├── app.py
├── cpu_scheduling.py
├── requirements.txt
└── README.md
```

## 👩‍💻 Author

**Hasnaa Hamdy Yehia Mohammad**

Computer Science and Artificial Intelligence Student

Beni-Suef University

Operating Systems – Final Project

---

⭐ If you find this project useful, feel free to explore the repository!
