# IBM Quantum Open Plan Starter (Qiskit SamplerV2)

> **10 minutes of real superconducting quantum hardware (QPU) every 28 days for free** (Pay-As-You-Go list rate starts at `$96/minute`).

Clean, minimal, production-style Python starter templates for running real circuits on **IBM Quantum Platform** (`https://quantum.cloud.ibm.com`) using the current **Qiskit Runtime V2 Primitives (`SamplerV2`)** and **`generate_preset_pass_manager`**.

Built and maintained by **Phuoc Toan Nguyen / [Thien Menh Studio](https://thienmenh.top)** (`contact@thienmenhstudio.com`).  
Full Vietnamese guide: https://thienmenh.top/meo-vat-ai/ibm-quantum-open-plan-mien-phi-10-phut-may-tinh-luong-tu-that-qiskit/

![IBM Quantum Open Plan Cover](assets/cover.webp)

---

## Why This Repo Exists (No Hype, Honest Engineering)

1. **What IBM Quantum Open Plan actually gives you:**
   - Up to **10 minutes (600 seconds / 10.00 RUs)** of real QPU runtime per rolling 28-day window at `$0` cost.
   - Compare with IBM Pay-As-You-Go billing starting at **`$96 USD / minute`** (per-second metering).
   - Access through `https://quantum.cloud.ibm.com` with an IBM Cloud API token.

2. **When a real QPU helps (and when it does NOT):**
   - **Good fit:** learning Qiskit 1.x/2.x V2 primitives, verifying entanglement (Bell / GHZ states), measuring real hardware readout/gate noise vs ideal simulation, small QAOA experiments, and Quantum Random Number Generation (QRNG) demos.
   - **NOT a GPU replacement:** noisy intermediate-scale quantum (NISQ) hardware does **not** beat PyTorch, LightGBM, or C++ on tabular ML, LLM inference, RAG, or standard Kaggle/Zindi leaderboards. Even Google Quantum AI's `$150,000` *Verifiable Quantum Circuit Compilation* Kaggle competition scores fault-tolerant circuits purely with classical verifiers (`kickmix` / Qualtran), not real QPU jobs.

![Workflow from Qiskit circuit to IBM QPU to measurement histogram](assets/workflow.webp)

---

## Quick Start

### 1. Install dependencies
```bash
python -m venv .venv
source .venv/bin/activate  # Windows PowerShell: .venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

### 2. Configure your IBM Quantum token safely (never commit secrets)
Set an environment variable for the current shell:

```bash
# Linux / macOS
export IBM_QUANTUM_TOKEN="YOUR_IBM_CLOUD_API_KEY"

# Windows PowerShell
$env:IBM_QUANTUM_TOKEN="YOUR_IBM_CLOUD_API_KEY"
```

Or save once locally via Python (stored in `~/.qiskit/qiskit-ibm.json`):
```python
from qiskit_ibm_runtime import QiskitRuntimeService
QiskitRuntimeService.save_account(channel="ibm_quantum_platform", token="YOUR_IBM_CLOUD_API_KEY", set_as_default=True)
```

### 3. Run the Bell State on real IBM quantum hardware
```bash
python bell_state_qpu.py --shots 1024
```
Tip: pass `--dry-run` first to inspect the transpiled ISA circuit and selected least-busy backend **without** consuming any of your 10-minute QPU quota.

### 4. Generate hardware-backed quantum random bytes (QRNG)
```bash
python qrng_qpu.py --qubits 8 --shots 16 --dry-run
python qrng_qpu.py --qubits 8 --shots 16
```

---

## Quota Hygiene Checklist

- Always test circuit syntax and transpilation locally (`--dry-run`) before submitting a QPU job.
- Start with `1024` shots (instead of `10000+`) when testing Bell or GHZ states.
- Select `service.least_busy(operational=True, simulator=False)` so jobs clear queues quickly and avoid stale sessions.
- Keep your IBM Cloud API key out of GitHub, public notebooks, and screenshots.

---

## Tiếng Việt (Tóm tắt nhanh)

Repository mã nguồn mở giúp chạy nhanh mạch lượng tử thật trên **IBM Quantum Open Plan** (miễn phí **10 phút QPU/28 ngày**, giá niêm yết Pay-As-You-Go từ `$96/phút`) bằng chuẩn mới nhất `qiskit-ibm-runtime` (`SamplerV2` + `generate_preset_pass_manager`):

- `bell_state_qpu.py`: tạo cặp qubit rối lượng tử (Bell State), đo phân phối xác suất `00` / `11` (và nhiễu thực tế `01` / `10`). Hỗ trợ `--dry-run` để kiểm tra trước mà không tốn giây QPU nào.
- `qrng_qpu.py`: sinh byte ngẫu nhiên từ phép đo chồng chập Hadamard trên chip lượng tử thật.
- Xem bài phân tích đầy đủ (kèm đánh giá thực tế Kaggle/Zindi) tại: https://thienmenh.top/meo-vat-ai/ibm-quantum-open-plan-mien-phi-10-phut-may-tinh-luong-tu-that-qiskit/

## License

MIT License. See [LICENSE](LICENSE).
