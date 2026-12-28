"""Minimal Bell State starter using Qiskit Runtime SamplerV2 on IBM Quantum hardware.

Safe by default:
- Reads IBM_QUANTUM_TOKEN from the environment (or your saved ~/.qiskit account).
- Supports --dry-run to transpile and inspect the target backend with zero QPU spend.
"""

from __future__ import annotations

import argparse
import os
from qiskit import QuantumCircuit
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler


def build_bell_circuit() -> QuantumCircuit:
    qc = QuantumCircuit(2, name="bell_state")
    qc.h(0)
    qc.cx(0, 1)
    qc.measure_all()
    return qc


def load_service() -> QiskitRuntimeService:
    token = os.environ.get("IBM_QUANTUM_TOKEN", "").strip()
    channel = os.environ.get("IBM_QUANTUM_CHANNEL", "ibm_quantum_platform").strip()
    if token:
        instance = os.environ.get("IBM_QUANTUM_INSTANCE", "").strip() or None
        return QiskitRuntimeService(channel=channel, token=token, instance=instance)
    return QiskitRuntimeService()


def main() -> None:
    parser = argparse.ArgumentParser(description="Run a 2-qubit Bell State on IBM Quantum hardware.")
    parser.add_argument("--shots", type=int, default=1024, help="Number of measurement shots (default: 1024).")
    parser.add_argument("--backend", type=str, default="", help="Optional specific backend name.")
    parser.add_argument("--opt-level", type=int, default=1, choices=[0, 1, 2, 3], help="Transpiler optimization level.")
    parser.add_argument("--dry-run", action="store_true", help="Transpile and print stats without submitting a QPU job.")
    args = parser.parse_args()

    qc = build_bell_circuit()
    service = load_service()
    backend = service.backend(args.backend) if args.backend else service.least_busy(operational=True, simulator=False)

    print(f"Selected backend : {backend.name} ({backend.num_qubits} qubits)")
    pm = generate_preset_pass_manager(backend=backend, optimization_level=args.opt_level)
    isa_circuit = pm.run(qc)
    print(f"ISA depth        : {isa_circuit.depth()}")
    print(f"ISA ops          : {dict(isa_circuit.count_ops())}")

    if args.dry_run:
        print("Dry-run complete. Zero QPU seconds consumed.")
        return

    sampler = Sampler(mode=backend)
    sampler.options.default_shots = args.shots
    job = sampler.run([isa_circuit])
    print(f"Job ID           : {job.job_id()}")
    print("Waiting for real quantum hardware result...")

    result = job.result()
    counts = result[0].data.meas.get_counts()
    total = sum(counts.values())
    ideal_hits = counts.get("00", 0) + counts.get("11", 0)
    print(f"Raw counts       : {counts}")
    print(f"Bell fidelity    : {ideal_hits / total:.4%} ({ideal_hits}/{total} in 00 or 11)")


if __name__ == "__main__":
    main()
