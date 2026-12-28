"""Quantum Random Number Generator (QRNG) demo using IBM Quantum SamplerV2.

Applies a Hadamard gate to N qubits in parallel and collects raw measurement bitstrings.
Note: Raw NISQ hardware bitstrings carry minor bias; apply a von Neumann or SHA-256 extractor
for uniform output in production experiments.
"""

from __future__ import annotations

import argparse
import hashlib
import os
from qiskit import QuantumCircuit
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler


def build_qrng_circuit(num_qubits: int) -> QuantumCircuit:
    qc = QuantumCircuit(num_qubits, name=f"qrng_{num_qubits}q")
    qc.h(range(num_qubits))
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
    parser = argparse.ArgumentParser(description="Sample raw quantum random bits on IBM Quantum hardware.")
    parser.add_argument("--qubits", type=int, default=8, help="Number of qubits in superposition (default: 8).")
    parser.add_argument("--shots", type=int, default=16, help="Number of measurement shots (default: 16).")
    parser.add_argument("--backend", type=str, default="", help="Optional specific backend name.")
    parser.add_argument("--dry-run", action="store_true", help="Transpile only without submitting a job.")
    args = parser.parse_args()

    qc = build_qrng_circuit(args.qubits)
    service = load_service()
    backend = service.backend(args.backend) if args.backend else service.least_busy(operational=True, simulator=False)

    pm = generate_preset_pass_manager(backend=backend, optimization_level=1)
    isa_circuit = pm.run(qc)
    print(f"Backend: {backend.name} | Qubits: {args.qubits} | Shots: {args.shots} | ISA depth: {isa_circuit.depth()}")

    if args.dry_run:
        print("Dry-run complete. Zero QPU seconds consumed.")
        return

    sampler = Sampler(mode=backend)
    sampler.options.default_shots = args.shots
    job = sampler.run([isa_circuit])
    print(f"Job ID: {job.job_id()}")

    result = job.result()
    bitstrings = result[0].data.meas.get_bitstrings()
    raw_bits = "".join(bitstrings)
    whitened_hex = hashlib.sha256(raw_bits.encode("ascii")).hexdigest()
    print(f"Raw bits ({len(raw_bits)}b): {raw_bits[:96]}{'...' if len(raw_bits) > 96 else ''}")
    print(f"SHA-256 whitened hex: {whitened_hex}")


if __name__ == "__main__":
    main()
