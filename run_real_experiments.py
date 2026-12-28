"""Run 3 real IBM Quantum hardware experiments in one batched SamplerV2 job:
1. Bell State (2-qubit entanglement fidelity vs readout/gate noise)
2. GHZ-5 State (5-qubit entanglement decoherence scaling)
3. QRNG-16 (16-qubit quantum random bit sampling + bias/entropy check)

Reads token securely from d:\\AI\\dola-local-studio-v4\\.makefun_shared\\ibm_quantum_key.txt
(or IBM_QUANTUM_TOKEN env var). NEVER prints or writes the API token.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import os
from datetime import datetime, timezone
from pathlib import Path

from qiskit import QuantumCircuit
from qiskit.transpiler.preset_passmanagers import generate_preset_pass_manager
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler

SHARED_KEY_PATH = Path(r"d:\AI\dola-local-studio-v4\.makefun_shared\ibm_quantum_key.txt")
OUT_PATH = Path(r"D:\AI\ibm-quantum-open-plan-starter\results\qpu_experiment_20261228.json")


def get_token() -> str:
    env_tok = os.environ.get("IBM_QUANTUM_TOKEN", "").strip()
    if env_tok:
        return env_tok
    if SHARED_KEY_PATH.exists():
        return SHARED_KEY_PATH.read_text(encoding="utf-8").strip()
    raise RuntimeError("Missing IBM Quantum API key.")


def shannon_entropy(bit_str: str) -> float:
    if not bit_str:
        return 0.0
    ones = bit_str.count("1")
    p1 = ones / len(bit_str)
    p0 = 1.0 - p1
    h = 0.0
    for p in (p0, p1):
        if p > 0:
            h -= p * math.log2(p)
    return h


def make_bell() -> QuantumCircuit:
    qc = QuantumCircuit(2, name="bell_2q")
    qc.h(0)
    qc.cx(0, 1)
    qc.measure_all()
    return qc


def make_ghz(n: int) -> QuantumCircuit:
    qc = QuantumCircuit(n, name=f"ghz_{n}q")
    qc.h(0)
    for i in range(n - 1):
        qc.cx(i, i + 1)
    qc.measure_all()
    return qc


def make_qrng(n: int) -> QuantumCircuit:
    qc = QuantumCircuit(n, name=f"qrng_{n}q")
    qc.h(range(n))
    qc.measure_all()
    return qc


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--shots-entangle", type=int, default=1024)
    parser.add_argument("--shots-qrng", type=int, default=1024)
    parser.add_argument("--backend", type=str, default="")
    args = parser.parse_args()

    token = get_token()
    instance = os.environ.get("IBM_QUANTUM_INSTANCE", "").strip() or None
    service = QiskitRuntimeService(channel="ibm_quantum_platform", token=token, instance=instance)

    try:
        usage = service.usage()
    except Exception as e:
        usage = {"error": str(e)}
    print("USAGE_BEFORE:", json.dumps(usage, default=str))

    backends = service.backends(operational=True, simulator=False)
    print("OPERATIONAL_REAL_BACKENDS:", [(b.name, b.num_qubits, b.status().pending_jobs) for b in backends])

    backend = service.backend(args.backend) if args.backend else service.least_busy(operational=True, simulator=False)
    print(f"SELECTED_BACKEND: {backend.name} ({backend.num_qubits} qubits, pending_jobs={backend.status().pending_jobs})")

    raw_circuits = [make_bell(), make_ghz(5), make_ghz(10), make_qrng(16)]
    pm = generate_preset_pass_manager(backend=backend, optimization_level=2)
    isa_circuits = [pm.run(c) for c in raw_circuits]

    transpile_info = []
    for raw, isa in zip(raw_circuits, isa_circuits):
        ops = {k: int(v) for k, v in isa.count_ops().items()}
        two_q = sum(v for k, v in ops.items() if k in ("cx", "cz", "ecr", "rzz"))
        info = {"name": raw.name, "qubits": raw.num_qubits, "isa_depth": isa.depth(), "two_qubit_gates": two_q, "ops": ops}
        transpile_info.append(info)
        print("TRANSPILED:", json.dumps(info))

    if args.dry_run:
        print("DRY_RUN_COMPLETE: zero QPU seconds consumed.")
        return

    # Submit as 4 PUBs in ONE SamplerV2 job to minimize queue wait & overhead
    pubs = [
        (isa_circuits[0], None, args.shots_entangle),
        (isa_circuits[1], None, args.shots_entangle),
        (isa_circuits[2], None, args.shots_entangle),
        (isa_circuits[3], None, args.shots_qrng),
    ]
    sampler = Sampler(mode=backend)
    job = sampler.run(pubs)
    job_id = job.job_id()
    print("JOB_ID:", job_id)
    print("Waiting for real superconducting QPU results...")

    result = job.result()
    try:
        metrics = job.metrics()
    except Exception as e:
        metrics = {"error": str(e)}

    # 1. Bell 2q
    bell_counts = result[0].data.meas.get_counts()
    bell_total = sum(bell_counts.values())
    bell_ideal = bell_counts.get("00", 0) + bell_counts.get("11", 0)

    # 2. GHZ 5q
    ghz5_counts = result[1].data.meas.get_counts()
    ghz5_total = sum(ghz5_counts.values())
    ghz5_ideal = ghz5_counts.get("00000", 0) + ghz5_counts.get("11111", 0)
    ghz5_top = sorted(ghz5_counts.items(), key=lambda kv: -kv[1])[:8]

    # 3. GHZ 10q
    ghz10_counts = result[2].data.meas.get_counts()
    ghz10_total = sum(ghz10_counts.values())
    ghz10_ideal = ghz10_counts.get("0" * 10, 0) + ghz10_counts.get("1" * 10, 0)
    ghz10_top = sorted(ghz10_counts.items(), key=lambda kv: -kv[1])[:8]

    # 4. QRNG 16q
    qrng_bits_list = result[3].data.meas.get_bitstrings()
    raw_bits = "".join(qrng_bits_list)
    ones = raw_bits.count("1")
    zeros = raw_bits.count("0")
    entropy = shannon_entropy(raw_bits)
    whitened = hashlib.sha256(raw_bits.encode("ascii")).hexdigest()

    try:
        usage_after = service.usage()
    except Exception as e:
        usage_after = {"error": str(e)}

    payload = {
        "timestamp_utc": datetime.now(timezone.utc).isoformat(),
        "backend": {
            "name": backend.name,
            "num_qubits": backend.num_qubits,
        },
        "job_id": job_id,
        "metrics": metrics,
        "usage_before": usage,
        "usage_after": usage_after,
        "transpile": transpile_info,
        "experiments": {
            "bell_2q": {
                "shots": bell_total,
                "ideal_hits": bell_ideal,
                "fidelity": round(bell_ideal / bell_total, 6),
                "counts": dict(sorted(bell_counts.items())),
            },
            "ghz_5q": {
                "shots": ghz5_total,
                "ideal_hits": ghz5_ideal,
                "fidelity": round(ghz5_ideal / ghz5_total, 6),
                "unique_bitstrings": len(ghz5_counts),
                "top_counts": ghz5_top,
            },
            "ghz_10q": {
                "shots": ghz10_total,
                "ideal_hits": ghz10_ideal,
                "fidelity": round(ghz10_ideal / ghz10_total, 6),
                "unique_bitstrings": len(ghz10_counts),
                "top_counts": ghz10_top,
            },
            "qrng_16q": {
                "shots": len(qrng_bits_list),
                "total_bits": len(raw_bits),
                "zeros": zeros,
                "ones": ones,
                "ones_ratio": round(ones / len(raw_bits), 6),
                "shannon_entropy_per_bit": round(entropy, 6),
                "raw_preview_128b": raw_bits[:128],
                "sha256_whitened_hex": whitened,
            },
        },
    }

    OUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    OUT_PATH.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print("SAVED_RESULTS:", OUT_PATH)
    print(json.dumps({
        "backend": backend.name,
        "job_id": job_id,
        "bell_2q_fidelity": payload["experiments"]["bell_2q"]["fidelity"],
        "bell_2q_counts": payload["experiments"]["bell_2q"]["counts"],
        "ghz_5q_fidelity": payload["experiments"]["ghz_5q"]["fidelity"],
        "ghz_10q_fidelity": payload["experiments"]["ghz_10q"]["fidelity"],
        "qrng_16q_ones_ratio": payload["experiments"]["qrng_16q"]["ones_ratio"],
        "qrng_16q_entropy": payload["experiments"]["qrng_16q"]["shannon_entropy_per_bit"],
        "metrics": metrics,
    }, indent=2, default=str))


if __name__ == "__main__":
    main()
