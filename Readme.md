# Distributed Systems Simulator

A desktop-based GUI application built with Python and Tkinter that simulates key concepts in Distributed Systems:

- Lamport Logical Clock
- Distributed Mutual Exclusion
- Deadlock Detection and Recovery

This project provides an interactive way to understand and visualize distributed system algorithms.

---

## Features

### 1. Lamport Logical Clock
Simulates Lamport timestamps and happens-before relationships.

**Supported Events:**
- Local event
- Send event
- Receive event

**Outputs:**
- Logical clock values for each process
- Happens-before relationships
- Message passing simulation

### 2. Mutual Exclusion
Simulates a timestamp-based distributed mutual exclusion algorithm similar to Ricart-Agrawala.

**Features:**
- Multiple processes (banks)
- Request, Reply, and Release messages
- Critical Section (CS) entry and exit
- Mutual exclusion verification

### 3. Deadlock Detection and Recovery
Uses a Wait-For Graph to detect cycles and recover from deadlocks.

**Features:**
- Process priorities
- Cycle detection using DFS
- Victim selection based on priority
- Recovery by terminating selected processes

---

## Technologies Used

- Python 3.x
- Tkinter
- ttk
- ScrolledText

---

## Project Structure

```text
distributed-system-simulator/
│── simulator.py
│── README.md