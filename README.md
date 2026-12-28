# IBM Quantum Open Plan Lab Report & Starter (Real 156-Qubit Data)

> **Real superconducting quantum hardware experiment on `ibm_kingston` (156 qubits):** 4 circuits, **4,096 shots**, **16,384 true quantum random bits**, **4 QPU charge seconds** (`0.052985` of `10.00` free RUs per 28 days).

Built and executed by **Phuoc Toan Nguyen / [Thien Menh Studio](https://thienmenh.top)** (`contact@thienmenhstudio.com`).  
Full Vietnamese lab report: https://thienmenh.top/meo-vat-ai/ibm-quantum-open-plan-mien-phi-10-phut-may-tinh-luong-tu-that-qiskit/

![Real ibm_kingston 156-qubit Benchmark Results](assets/results_ibm_kingston.png)

---

## Verified Hardware Run (`dcp9bpu3bgfs73e163u0`)

| Metadata | Value |
| :--- | :--- |
| **Backend** | **`ibm_kingston`** (156 superconducting qubits; `ibm_fez` also online) |
| **Job ID** | **`dcp9bpu3bgfs73e163u0`** |
| **Timestamp (UTC)** | `2026-12-28T17:01:27Z` to `17:01:33Z` |
| **SDK** | `qiskit 2.6.3` + `qiskit-ibm-runtime 0.53.0` (`SamplerV2`) |
| **QPU Charge Time** | **`4 seconds`** (`0.052985 RUs` out of `10.00 RUs / 600s` free Open Plan) |
| **Remaining Quota** | **`596 seconds` / `9.947015 RUs`** |
| **Raw JSON Log** | [`results/qpu_experiment_20261228.json`](results/qpu_experiment_20261228.json) |

### Measured Results (1,024 Shots per Circuit, All 4 PUBs in One Job)

| Experiment | Qubits | 2Q Gates (`cz`) | ISA Depth | Ideal Hits | **Fidelity** | Unique Bitstrings |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Bell State (`bell_2q`)** | 2 | 1 | 7 | `1,015 / 1,024` | **`99.12%`** | `4` (`00: 492`, `11: 523`, `01: 4`, `10: 5`) |
| **GHZ-5 (`ghz_5q`)** | 5 | 4 | 16 | `944 / 1,024` | **`92.19%`** | `16` (`00000: 488`, `11111: 456`) |
| **GHZ-10 (`ghz_10q`)** | 10 | 9 | 31 | `760 / 1,024` | **`74.22%`** | `58` (`0000000000: 411`, `1111111111: 349`) |

- **Notable NISQ noise signature in GHZ-10:** The largest non-ideal clusters were **`1111100000` (40 hits)**, **`0000100000` (29 hits)**, and **`0000011111` (28 hits)** — a textbook single mid-chain two-qubit/readout flip around qubit 5 splitting the 10-qubit entangled string in half.
- **QRNG-16 (16 qubits × 1,024 shots = `16,384` bits, 0 two-qubit gates, ISA depth 4):**
  - `zeros`: **`8,316`** (`50.76%`) vs `ones`: **`8,068`** (`49.24%`) — slight physical bias toward `|0>` (`T1` relaxation / readout asymmetry).
  - **Shannon entropy:** **`0.999835 bits/bit`** (ideal `1.000000`).
  - **SHA-256 whitened digest:** `317e51c6a4f58b73825097933d06f0eb83970fbcb1e11848d37fe8b459055d5f`

---

## Why This Matters (Honest Engineering Takeaway)

1. **IBM Quantum Open Plan is real and cheap to experiment on:** All four experiments above consumed just **4 seconds** (0.53% of your monthly 10-minute free quota; equivalent to ~`$6.40` at Pay-As-You-Go `$96/min`).
2. **NISQ error scaling is real:** Going from 2 qubits (`99.12%`) to 10 qubits (`74.22%`) dropped fidelity by **24.9 percentage points** with only 9 native `cz` gates.
3. **Not a GPU replacement for Kaggle/Zindi ML:** Noisy qubits cannot beat PyTorch, LightGBM, or C++ on tabular, NLP, or RAG competitions. Even Google Quantum AI's `$150,000` *Verifiable Quantum Circuit Compilation* Kaggle competition evaluates fault-tolerant circuits with classical verifiers (`kickmix` / Qualtran), not live QPU runs.

---

## Reproduce It Yourself

```bash
pip install -r requirements.txt
export IBM_QUANTUM_TOKEN="YOUR_IBM_CLOUD_API_KEY"

# Check transpiled ISA circuit and least-busy chip with zero QPU spend:
python bell_state_qpu.py --dry-run

# Run full 4-circuit benchmark (Bell 2q + GHZ 5q + GHZ 10q + QRNG 16q):
python run_real_experiments.py
```

Note: In `qiskit-ibm-runtime 0.53.0`, all PUBs submitted in a single `SamplerV2` job must use the same `shots` count (here `1024`).

![Editorial Cover](assets/cover.webp)

## License

MIT License. See [LICENSE](LICENSE).
