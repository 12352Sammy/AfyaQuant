"""
Grover's Search Algorithm - Health Diagnosis Demo
==================================================
This program demonstrates quantum speedup by searching a small database
of symptom patterns to find a matching diagnosis.

Classical approach: O(N) - check each entry one by one
Quantum approach: O(√N) - Grover's algorithm amplifies the correct answer
"""

from qiskit import QuantumCircuit, QuantumRegister, ClassicalRegister
from qiskit_aer import AerSimulator
from qiskit.visualization import plot_histogram
import matplotlib.pyplot as plt

# ============================================================================
# STEP 1: DEFINE THE PROBLEM - Our "Database" of Symptom Patterns
# ============================================================================
# We'll use 3 qubits, giving us 8 possible states (2^3 = 8)
# Each state represents a different symptom pattern in our database

print("=" * 70)
print("GROVER'S SEARCH ALGORITHM - HEALTH DIAGNOSIS DEMO")
print("=" * 70)

# Define our small database of symptom patterns
# Using 3 qubits means we have 8 possible entries (000 to 111)
database = {
    '000': 'No symptoms - Healthy',
    '001': 'Mild fever, cough',
    '010': 'Headache, fatigue',
    '011': 'Fever, cough, fatigue',  # <-- TARGET: This is our diagnosis
    '100': 'Sore throat, runny nose',
    '101': 'High fever, body aches',
    '110': 'Chest pain, shortness of breath',
    '111': 'Severe symptoms - Emergency'
}

# The target state we're searching for (the correct diagnosis)
target_state = '011'  # Represents "Fever, cough, fatigue"

print("\n📋 DATABASE OF SYMPTOM PATTERNS:")
print("-" * 70)
for state, description in database.items():
    marker = " ← TARGET" if state == target_state else ""
    print(f"  State {state}: {description}{marker}")
print("-" * 70)

print(f"\n🎯 Searching for target state: |{target_state}⟩")
print(f"   (Corresponds to: '{database[target_state]}')")

# ============================================================================
# STEP 2: CREATE THE QUANTUM CIRCUIT
# ============================================================================
# We need:
#   - 3 qubits for our database (to represent 8 states)
#   - 3 classical bits to measure the result

num_qubits = 3
qr = QuantumRegister(num_qubits, 'q')
cr = ClassicalRegister(num_qubits, 'c')
circuit = QuantumCircuit(qr, cr)

print("\n🔧 INITIALIZING QUANTUM CIRCUIT")
print(f"   - {num_qubits} qubits (can represent 2^{num_qubits} = {2**num_qubits} states)")
print(f"   - {num_qubits} classical bits for measurement")

# ============================================================================
# STEP 3: INITIALIZE QUBITS IN SUPERPOSITION
# ============================================================================
# Apply Hadamard gates to put all qubits in superposition
# This creates an equal probability of measuring any state (000 to 111)

print("\n📊 STEP 1: Initialize qubits in superposition (Hadamard gates)")
print("   Each qubit is put into a superposition of |0⟩ and |1⟩")
print("   This gives us equal probability for all 8 states initially")

for qubit in range(num_qubits):
    circuit.h(qubit)

# ============================================================================
# STEP 4: DEFINE THE ORACLE
# ============================================================================
# The oracle is the "black box" that knows the answer.
# It flips the phase of the target state (multiplies by -1) but leaves
# all other states unchanged.
#
# How it works: For each qubit in the target state that is '1', we apply
# a Z gate (phase flip). For qubits that are '0', we use X gates to flip
# them to '1', apply Z, then flip back. This is controlled by CNOT gates.

print("\n🎯 STEP 2: Define the Oracle (marks the target state)")
print(f"   The oracle flips the phase of |{target_state}⟩ (multiplies by -1)")
print("   This is like the oracle saying 'this is the answer'")

# Convert target state string to list of bits
# Note: In quantum computing, the rightmost bit is qubit 0
# So '011' means qubit 2=0, qubit 1=1, qubit 0=1
# We reverse the string to get the correct qubit ordering
target_bits = [int(bit) for bit in target_state[::-1]]

# Build the oracle
# For each qubit, if the target bit is 0, we need to flip it first (X gate)
# Then apply Z gate to flip the phase
# Then flip back if needed

# First, flip qubits that should be 0 in the target state (so they're 1 for the Z gate)
for i, bit in enumerate(target_bits):
    if bit == 0:
        circuit.x(i)

# Apply controlled-Z operation (using CNOT and single-qubit Z gates)
# This flips the phase of the |111⟩ state (after the X flips above)
circuit.h(num_qubits - 1)
circuit.mcx(list(range(num_qubits - 1)), num_qubits - 1)  # Multi-controlled X
circuit.h(num_qubits - 1)

# Flip back the qubits we flipped earlier
for i, bit in enumerate(target_bits):
    if bit == 0:
        circuit.x(i)

print("   Oracle circuit added ✓")

# ============================================================================
# STEP 5: DEFINE THE DIFFUSER (AMPLITUDE AMPLIFICATION)
# ============================================================================
# The diffuser reflects all amplitudes about the average.
# This is equivalent to: |s⟩ → 2|s⟩⟨s| - I (where |s⟩ is the superposition state)
#
# Effect: States with negative phase (our target) get amplified,
#         states with positive phase get reduced

print("\n🔄 STEP 3: Define the Diffuser (Amplitude Amplification)")
print("   The diffuser reflects amplitudes about the average")
print("   This amplifies the target state and reduces others")

# Apply Hadamard to all qubits
for qubit in range(num_qubits):
    circuit.h(qubit)

# Apply X gates to all qubits
for qubit in range(num_qubits):
    circuit.x(qubit)

# Apply controlled-Z (same as in oracle)
circuit.h(num_qubits - 1)
circuit.mcx(list(range(num_qubits - 1)), num_qubits - 1)
circuit.h(num_qubits - 1)

# Apply X gates to all qubits
for qubit in range(num_qubits):
    circuit.x(qubit)

# Apply Hadamard to all qubits
for qubit in range(num_qubits):
    circuit.h(qubit)

print("   Diffuser circuit added ✓")

# ============================================================================
# STEP 6: CALCULATE OPTIMAL NUMBER OF ITERATIONS
# ============================================================================
# For N items, we need approximately (π/4) * √N iterations
# For N=8: (π/4) * √8 ≈ 2.22, so we use 2 iterations

import math

N = 2**num_qubits  # Total number of states
optimal_iterations = math.floor((math.pi / 4) * math.sqrt(N))

print(f"\n🔢 STEP 4: Calculate optimal number of Grover iterations")
print(f"   For N={N} items, optimal iterations = (π/4) × √{N} ≈ {optimal_iterations}")
print(f"   Classical search would need up to {N} checks")
print(f"   Grover's algorithm needs only ~{optimal_iterations} iterations!")

# ============================================================================
# STEP 7: BUILD COMPLETE GROVER CIRCUIT
# ============================================================================
# We repeat: Oracle → Diffuser for the optimal number of iterations

print(f"\n🔁 STEP 5: Build complete Grover circuit ({optimal_iterations} iterations)")
print("   Each iteration: Oracle → Diffuser")

# We already did one iteration above, so we need (optimal_iterations - 1) more
for iteration in range(optimal_iterations - 1):
    # Oracle
    target_bits = [int(bit) for bit in target_state[::-1]]
    for i, bit in enumerate(target_bits):
        if bit == 0:
            circuit.x(i)
    circuit.h(num_qubits - 1)
    circuit.mcx(list(range(num_qubits - 1)), num_qubits - 1)
    circuit.h(num_qubits - 1)
    for i, bit in enumerate(target_bits):
        if bit == 0:
            circuit.x(i)
    
    # Diffuser
    for qubit in range(num_qubits):
        circuit.h(qubit)
    for qubit in range(num_qubits):
        circuit.x(qubit)
    circuit.h(num_qubits - 1)
    circuit.mcx(list(range(num_qubits - 1)), num_qubits - 1)
    circuit.h(num_qubits - 1)
    for qubit in range(num_qubits):
        circuit.x(qubit)
    for qubit in range(num_qubits):
        circuit.h(qubit)

print(f"   Completed {optimal_iterations} total iterations ✓")

# ============================================================================
# STEP 8: MEASURE THE QUBITS
# ============================================================================
print("\n📏 STEP 6: Measure all qubits")
print("   Collapsing quantum states to classical bits")

circuit.measure(qr, cr)

# ============================================================================
# STEP 9: RUN ON QUANTUM SIMULATOR
# ============================================================================
print("\n🚀 STEP 7: Run circuit on AerSimulator")
print("   Simulating 1000 shots (measurements)")

# Use AerSimulator (modern Qiskit approach)
simulator = AerSimulator()
job = simulator.run(circuit, shots=1000)
result = job.result()
counts = result.get_counts()

print("   Simulation complete ✓")

# ============================================================================
# STEP 10: ANALYZE AND DISPLAY RESULTS
# ============================================================================
print("\n" + "=" * 70)
print("RESULTS")
print("=" * 70)

print("\n📊 MEASUREMENT RESULTS (1000 shots):")
print("-" * 70)
print(f"{'State':<10} {'Count':<10} {'Probability':<15} {'Diagnosis'}")
print("-" * 70)

# Sort by count (highest first)
sorted_counts = sorted(counts.items(), key=lambda x: x[1], reverse=True)

for state, count in sorted_counts:
    probability = count / 1000
    diagnosis = database.get(state, 'Unknown')
    marker = " ← ✓ FOUND!" if state == target_state else ""
    print(f"|{state}⟩     {count:<10} {probability*100:>6.2f}%        {diagnosis}{marker}")

print("-" * 70)

# Calculate success rate
target_count = counts.get(target_state, 0)
success_rate = (target_count / 1000) * 100

print(f"\n✅ Success Rate: {success_rate:.1f}%")
print(f"   Target state |{target_state}⟩ was measured {target_count} out of 1000 times")

# Compare to classical
print(f"\n📚 CLASSICAL vs QUANTUM COMPARISON:")
print(f"   Classical linear search: Up to {N} checks worst case")
print(f"   Grover's algorithm: ~{optimal_iterations} iterations (quantum speedup!)")
print(f"   Speedup factor: ~{N/optimal_iterations:.1f}x")

# ============================================================================
# STEP 11: VISUALIZE RESULTS
# ============================================================================
print("\n📈 STEP 8: Generating histogram visualization...")

# Create histogram
fig, ax = plt.subplots(figsize=(10, 6))

states = list(counts.keys())
values = list(counts.values())

# Color the target state differently
colors = ['#FF6B6B' if state == target_state else '#4ECDC4' for state in states]

bars = ax.bar(states, values, color=colors, edgecolor='black', linewidth=1.5)

# Add value labels on bars
for bar, value in zip(bars, values):
    height = bar.get_height()
    ax.text(bar.get_x() + bar.get_width()/2., height,
            f'{value}\n({value/1000*100:.1f}%)',
            ha='center', va='bottom', fontweight='bold')

ax.set_xlabel('Quantum State', fontsize=12, fontweight='bold')
ax.set_ylabel('Measurement Count', fontsize=12, fontweight='bold')
ax.set_title('Grover\'s Algorithm Results: Symptom Pattern Search\n' +
             f'Target State |{target_state}⟩ ({database[target_state]})',
             fontsize=14, fontweight='bold')

# Add legend
from matplotlib.patches import Patch
legend_elements = [Patch(facecolor='#FF6B6B', edgecolor='black', label='Target State (Correct Diagnosis)'),
                   Patch(facecolor='#4ECDC4', edgecolor='black', label='Other States')]
ax.legend(handles=legend_elements, loc='upper right')

ax.grid(axis='y', alpha=0.3, linestyle='--')
ax.set_ylim(0, max(values) * 1.2)

plt.tight_layout()
plt.savefig('grover_results.png', dpi=150, bbox_inches='tight')
print("   Histogram saved to 'grover_results.png' ✓")

# ============================================================================
# SUMMARY
# ============================================================================
print("\n" + "=" * 70)
print("SUMMARY")
print("=" * 70)
print(f"""
🎯 PROBLEM: Searching an unsorted database of {N} symptom patterns
   to find the matching diagnosis.

⚡ CLASSICAL APPROACH: O(N) = O(8)
   Check each entry one by one. Worst case: 8 checks.

🚀 QUANTUM APPROACH: O(√N) = O(2.83)
   Grover's algorithm amplifies the correct answer using:
   1. Oracle: Marks the target state with a phase flip
   2. Diffuser: Amplifies the marked state's probability
   3. Repeat ~{optimal_iterations} times for optimal results

📊 RESULTS:
   Target state |{target_state}⟩ found with {success_rate:.1f}% probability
   This demonstrates quantum speedup for search problems!

💡 KEY INSIGHT:
   By using quantum superposition and amplitude amplification,
   we can search unsorted databases quadratically faster than
   classical algorithms. This has applications in:
   - Medical diagnosis (as shown here)
   - Database search
   - Optimization problems
   - Cryptography
""")

print("=" * 70)
print("Demo complete! Check 'grover_results.png' for visualization.")
print("=" * 70)