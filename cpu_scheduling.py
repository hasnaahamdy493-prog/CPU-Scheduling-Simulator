
# ==========================================
# CPU SCHEDULING SIMULATOR
# Revised Version
# ==========================================


# ==========================================
# VALIDATION
# ==========================================

def validate_processes(processes):
    """Validate process data before scheduling."""

    if not processes:
        raise ValueError("At least one process is required.")

    required = {"pid", "arrival", "burst"}

    for p in processes:
        if not required.issubset(p):
            raise ValueError(
                "Each process must contain pid, arrival, and burst."
            )

        if not isinstance(p["arrival"], (int, float)):
            raise ValueError("Arrival time must be numeric.")

        if not isinstance(p["burst"], (int, float)):
            raise ValueError("Burst time must be numeric.")

        if p["arrival"] < 0:
            raise ValueError("Arrival time cannot be negative.")

        if p["burst"] <= 0:
            raise ValueError("Burst time must be greater than zero.")

        if "priority" in p:
            if not isinstance(p["priority"], (int, float)):
                raise ValueError("Priority must be numeric.")

            if p["priority"] < 1:
                raise ValueError("Priority must be at least 1.")

    pids = [p["pid"] for p in processes]

    if len(pids) != len(set(pids)):
        raise ValueError("Process IDs must be unique.")


def validate_priority(processes):
    """Check that every process has a priority."""

    if any("priority" not in p for p in processes):
        raise ValueError("Priority is required for every process.")


def validate_quantum(quantum):
    if (
        not isinstance(quantum, (int, float))
        or isinstance(quantum, bool)
        or quantum <= 0
    ):
        raise ValueError("Time quantum must be greater than zero.")


def calculate_averages(results):

    n = len(results)

    return {
        "Average Waiting Time":
            sum(p["Waiting Time"] for p in results) / n,

        "Average Turnaround Time":
            sum(p["Turnaround Time"] for p in results) / n,

        "Average Response Time":
            sum(p["Response Time"] for p in results) / n
    }


def make_result(process, start, completion):
    """Create the final result row for a process."""

    arrival = process["arrival"]
    burst = process["burst"]

    turnaround = completion - arrival

    result = {
        "PID": process["pid"],
        "Arrival Time": arrival,
        "Burst Time": burst,
        "Start Time": start,
        "Completion Time": completion,
        "Turnaround Time": turnaround,
        "Waiting Time": turnaround - burst,
        "Response Time": start - arrival
    }

    if "priority" in process:
        result["Priority"] = process["priority"]

    return result


# ==========================================
# 1. FCFS
# First Come First Served
# ==========================================

def fcfs(processes):

    validate_processes(processes)

    # Stable ordering: arrival time, then original input order
    queue = sorted(
        enumerate(processes),
        key=lambda item: item[1]["arrival"]
    )

    current_time = 0
    timeline = []
    results = []

    for _, process in queue:

        arrival = process["arrival"]
        burst = process["burst"]

        if current_time < arrival:

            timeline.append({
                "pid": "IDLE",
                "start": current_time,
                "end": arrival
            })

            current_time = arrival

        start = current_time
        completion = start + burst

        timeline.append({
            "pid": process["pid"],
            "start": start,
            "end": completion
        })

        results.append(
            make_result(process, start, completion)
        )

        current_time = completion

    return results, timeline, calculate_averages(results)


# ==========================================
# 2. SJF
# Non-Preemptive Shortest Job First
# ==========================================

def sjf(processes):

    validate_processes(processes)

    remaining = [
        (index, process.copy())
        for index, process in enumerate(processes)
    ]

    current_time = 0
    timeline = []
    results = []

    while remaining:

        ready = [
            item for item in remaining
            if item[1]["arrival"] <= current_time
        ]

        if not ready:

            next_arrival = min(
                item[1]["arrival"] for item in remaining
            )

            timeline.append({
                "pid": "IDLE",
                "start": current_time,
                "end": next_arrival
            })

            current_time = next_arrival
            continue

        # Shortest burst, then earliest arrival, then input order
        selected = min(
            ready,
            key=lambda item: (
                item[1]["burst"],
                item[1]["arrival"],
                item[0]
            )
        )

        index, process = selected

        start = current_time
        completion = start + process["burst"]

        timeline.append({
            "pid": process["pid"],
            "start": start,
            "end": completion
        })

        results.append(
            make_result(process, start, completion)
        )

        current_time = completion
        remaining.remove(selected)

    return results, timeline, calculate_averages(results)


# ==========================================
# 3. SRTF
# Preemptive Shortest Job First
# ==========================================

def srtf(processes):

    validate_processes(processes)

    remaining = {
        p["pid"]: p["burst"] for p in processes
    }

    process_order = {
        p["pid"]: index for index, p in enumerate(processes)
    }

    current_time = 0
    completed = 0
    n = len(processes)

    timeline = []
    results = {}
    first_start = {}

    while completed < n:

        ready = [
            p for p in processes
            if p["arrival"] <= current_time
            and remaining[p["pid"]] > 0
        ]

        if not ready:

            next_arrival = min(
                p["arrival"] for p in processes
                if remaining[p["pid"]] > 0
            )

            timeline.append({
                "pid": "IDLE",
                "start": current_time,
                "end": next_arrival,
                "Remaining Before": "-",
                "Remaining Time": "-"
            })

            current_time = next_arrival
            continue

        # Smallest remaining time
        # Tie: earliest arrival, then input order
        process = min(
            ready,
            key=lambda p: (
                remaining[p["pid"]],
                p["arrival"],
                process_order[p["pid"]]
            )
        )

        pid = process["pid"]

        if pid not in first_start:
            first_start[pid] = current_time

        remaining_before = remaining[pid]
        remaining[pid] -= 1

        timeline.append({
            "pid": pid,
            "start": current_time,
            "end": current_time + 1,
            "Remaining Before": remaining_before,
            "Remaining Time": remaining[pid]
        })

        current_time += 1

        if remaining[pid] == 0:

            completed += 1

            results[pid] = make_result(
                process,
                first_start[pid],
                current_time
            )

    final_results = [
        results[p["pid"]] for p in processes
    ]

    return (
        final_results,
        timeline,
        calculate_averages(final_results)
    )


# ==========================================
# 4. ROUND ROBIN
# ==========================================

def round_robin(processes, quantum):

    validate_processes(processes)
    validate_quantum(quantum)

    remaining = {
        p["pid"]: p["burst"] for p in processes
    }

    process_map = {
        p["pid"]: p for p in processes
    }

    ready_queue = []

    timeline = []
    results = {}
    first_start = {}

    current_time = 0
    completed = 0
    n = len(processes)

    arrivals = sorted(
        enumerate(processes),
        key=lambda item: item[1]["arrival"]
    )

    i = 0

    while completed < n:

        # Add all processes that have arrived
        while (
            i < n
            and arrivals[i][1]["arrival"] <= current_time
        ):
            ready_queue.append(arrivals[i][1]["pid"])
            i += 1

        if not ready_queue:

            next_arrival = arrivals[i][1]["arrival"]

            if current_time < next_arrival:
                timeline.append({
                    "pid": "IDLE",
                    "start": current_time,
                    "end": next_arrival
                })

            current_time = next_arrival
            continue

        pid = ready_queue.pop(0)
        process = process_map[pid]

        if pid not in first_start:
            first_start[pid] = current_time

        run_time = min(quantum, remaining[pid])

        start = current_time
        end = start + run_time

        timeline.append({
            "pid": pid,
            "start": start,
            "end": end
        })

        current_time = end
        remaining[pid] -= run_time

        # New arrivals enter the queue before the
        # unfinished process is returned to its end.
        while (
            i < n
            and arrivals[i][1]["arrival"] <= current_time
        ):
            ready_queue.append(arrivals[i][1]["pid"])
            i += 1

        if remaining[pid] > 0:

            ready_queue.append(pid)

        else:

            completed += 1

            results[pid] = make_result(
                process,
                first_start[pid],
                current_time
            )

    final_results = [
        results[p["pid"]] for p in processes
    ]

    return (
        final_results,
        timeline,
        calculate_averages(final_results)
    )


# ==========================================
# 5. NON-PREEMPTIVE PRIORITY
# ==========================================

def priority_non_preemptive(processes):

    validate_processes(processes)
    validate_priority(processes)

    remaining = [
        (index, process.copy())
        for index, process in enumerate(processes)
    ]

    current_time = 0
    timeline = []
    results = []

    while remaining:

        ready = [
            item for item in remaining
            if item[1]["arrival"] <= current_time
        ]

        if not ready:

            next_arrival = min(
                item[1]["arrival"] for item in remaining
            )

            timeline.append({
                "pid": "IDLE",
                "start": current_time,
                "end": next_arrival
            })

            current_time = next_arrival
            continue

        # Smaller priority number = higher priority
        # Tie: earliest arrival, then input order
        selected = min(
            ready,
            key=lambda item: (
                item[1]["priority"],
                item[1]["arrival"],
                item[0]
            )
        )

        index, process = selected

        start = current_time
        completion = start + process["burst"]

        timeline.append({
            "pid": process["pid"],
            "start": start,
            "end": completion
        })

        results.append(
            make_result(process, start, completion)
        )

        current_time = completion
        remaining.remove(selected)

    return results, timeline, calculate_averages(results)


# ==========================================
# 6. PREEMPTIVE PRIORITY
# ==========================================

def priority_preemptive(processes):

    validate_processes(processes)
    validate_priority(processes)

    remaining = {
        p["pid"]: p["burst"] for p in processes
    }

    process_order = {
        p["pid"]: index for index, p in enumerate(processes)
    }

    current_time = 0
    completed = 0
    n = len(processes)

    timeline = []
    results = {}
    first_start = {}

    while completed < n:

        ready = [
            p for p in processes
            if p["arrival"] <= current_time
            and remaining[p["pid"]] > 0
        ]

        if not ready:

            next_arrival = min(
                p["arrival"] for p in processes
                if remaining[p["pid"]] > 0
            )

            timeline.append({
                "pid": "IDLE",
                "start": current_time,
                "end": next_arrival,
                "Remaining Time": "-"
            })

            current_time = next_arrival
            continue

        # Highest priority first
        # Tie: earliest arrival, then input order
        process = min(
            ready,
            key=lambda p: (
                p["priority"],
                p["arrival"],
                process_order[p["pid"]]
            )
        )

        pid = process["pid"]

        if pid not in first_start:
            first_start[pid] = current_time

        remaining[pid] -= 1

        timeline.append({
            "pid": pid,
            "start": current_time,
            "end": current_time + 1,
            "Remaining Time": remaining[pid]
        })

        current_time += 1

        if remaining[pid] == 0:

            completed += 1

            results[pid] = make_result(
                process,
                first_start[pid],
                current_time
            )

    final_results = [
        results[p["pid"]] for p in processes
    ]

    return (
        final_results,
        timeline,
        calculate_averages(final_results)
    )


# ==========================================
# 7. PRIORITY WITH ROUND ROBIN
# ==========================================

def priority_round_robin(processes, quantum):

    validate_processes(processes)
    validate_priority(processes)
    validate_quantum(quantum)

    remaining = {
        p["pid"]: p["burst"] for p in processes
    }

    process_map = {
        p["pid"]: p for p in processes
    }

    # Original input order is preserved for equal arrivals
    arrivals = sorted(
        enumerate(processes),
        key=lambda item: item[1]["arrival"]
    )

    ready_queues = {}

    # Track quantum already used by each process.
    # This allows an interrupted process to retain
    # its unused quantum when a higher priority arrives.
    quantum_used = {
        p["pid"]: 0 for p in processes
    }

    timeline = []
    results = {}
    first_start = {}

    current_time = 0
    completed = 0
    i = 0

    current_pid = None

    while completed < len(processes):

        # Add newly arrived processes
        while (
            i < len(arrivals)
            and arrivals[i][1]["arrival"] <= current_time
        ):

            process = arrivals[i][1]

            ready_queues.setdefault(
                process["priority"], []
            ).append(process["pid"])

            i += 1

        # Check whether a higher-priority process arrived
        if current_pid is not None:

            current_priority = process_map[current_pid]["priority"]

            higher_priorities = [
                priority
                for priority, queue in ready_queues.items()
                if queue and priority < current_priority
            ]

            if higher_priorities:

                # Preserve the interrupted process's turn
                # and its unused quantum.
                ready_queues.setdefault(
                    current_priority, []
                ).insert(0, current_pid)

                current_pid = None

        # Select the highest-priority ready process
        if current_pid is None:

            available = [
                priority
                for priority, queue in ready_queues.items()
                if queue
            ]

            if not available:

                if i >= len(arrivals):
                    break

                next_arrival = arrivals[i][1]["arrival"]

                if current_time < next_arrival:

                    timeline.append({
                        "pid": "IDLE",
                        "start": current_time,
                        "end": next_arrival,
                        "Remaining Time": "-"
                    })

                current_time = next_arrival
                continue

            selected_priority = min(available)

            current_pid = ready_queues[
                selected_priority
            ].pop(0)

        pid = current_pid
        process = process_map[pid]

        if pid not in first_start:
            first_start[pid] = current_time

        remaining_before = remaining[pid]

        # Execute one time unit to detect new arrivals
        remaining[pid] -= 1

        timeline.append({
            "pid": pid,
            "start": current_time,
            "end": current_time + 1,
            "Remaining Before": remaining_before,
            "Remaining Time": remaining[pid]
        })

        current_time += 1
        quantum_used[pid] += 1

        # Process completed
        if remaining[pid] == 0:

            results[pid] = make_result(
                process,
                first_start[pid],
                current_time
            )

            completed += 1
            current_pid = None
            quantum_used[pid] = 0

        # Time quantum expired
        elif quantum_used[pid] >= quantum:

            priority = process["priority"]

            ready_queues.setdefault(
                priority, []
            ).append(pid)

            current_pid = None
            quantum_used[pid] = 0

    final_results = [
        results[p["pid"]] for p in processes
    ]

    return (
        final_results,
        timeline,
        calculate_averages(final_results)
    )
