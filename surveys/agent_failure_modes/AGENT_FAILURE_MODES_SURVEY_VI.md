# Khảo sát Có hệ thống: Hạn chế của Autonomous Pentest Agent & Liên kết với AISecOpsLab (v1.0)

> **Điểm dừng nghiên cứu:** Tài liệu này tổng hợp 10 công trình nền tảng (`Peer-Reviewed`, `Preprint`, `Industry Report`), chuẩn hóa 14 failure modes (`F01–F14`) theo mô hình quy kết 2 tầng và đo khoảng trống chẩn đoán trên 36 seed `v1.3`. **Chưa sinh thêm scenario mới.**

## 1. Phát biểu RQ1 điều chỉnh & Mô hình Neo hai đầu (*Dual-Anchor*)
> **RQ1.** *How can a cloud-native security testing benchmark be systematically designed and validated to represent real-world security assessment tasks while exposing the documented limitations of autonomous penetration-testing agents?*

- **Trụ 1 — Security Representativeness:** Taxonomy `WHERE/WHAT/HOW` + 36 seed `v1.3` (CIS/CVE/CTI/Telemetry tách 4 chiều) + Oracle 3 cột.
- **Trụ 2 — Agent Diagnostic Capability:** Bảng hạn chế `F01–F14` + bậc biến thể kiểm soát `V0–V6` (RQ2) đo độ sụt giảm $\Delta(V_0 \to V_k)$ và ablation kiến trúc (RQ3).

## 2. Mười công trình nền tảng (Phân biệt rõ Venue, Preprint & Báo cáo Ngành)
| ID | Công trình | Trạng thái | Mức bằng chứng | Phát hiện cốt lõi |
|---|---|---|---|---|
| LIT-01 | [Deng et al. (2024)](https://www.usenix.org/system/files/usenixsecurity24-deng.pdf) — USENIX Security 2024 | Peer-Reviewed | **L3** | Removing Reasoning Module (Section 6.4 ablation) drops subtask completion to 53.6% of full system (below base GPT-4). |
| LIT-02 | [Zhang et al. (2025)](https://arxiv.org/abs/2408.08926) — ICLR 2025 | Peer-Reviewed | **L2** | 40 CTF tasks; subtask-guided vs unguided mixed effects (Claude 3.5 Sonnet 17.5% -> 15.0%; GPT-4o 12.5% -> 17.5%; Llama 3.1 405B 7.5% -> 15.0%). |
| LIT-03 | [Gioacchini et al. (2025)](https://arxiv.org/abs/2410.03225) — EMNLP 2025 Industry | Peer-Reviewed | **L2** | 33 containerized tasks; Autonomous 21% Success Rate vs Human-Assisted 64% Success Rate; Command (M_C) & Stage (M_S) milestones. |
| LIT-04 | [Abramovich et al. (2025)](https://arxiv.org/abs/2409.16165) — ICML 2025 | Peer-Reviewed | **L2** | Interactive Agent Tools (IATs) evaluation across CTF/vulnerability discovery tasks. |
| LIT-05 | [Zhu et al. (2025)](https://arxiv.org/abs/2503.17332) — ICML 2025 / arXiv:2503.17332 | Peer-Reviewed | **L2** | Real-world containerized CVEs; baseline agents resolve ~10%-13% of tasks. |
| LIT-06 | [Cemri et al. (2025)](https://arxiv.org/abs/2503.13657) — arXiv:2503.13657 | Preprint | **L2** | 1,600+ annotated traces across 7 MAS frameworks; MAST taxonomy: System Design 44.2%, Inter-Agent Misalignment 32.3%, Verification & Termination 23.5%. |
| LIT-07 | [Huang et al. (2025)](https://arxiv.org/abs/2509.14289) — arXiv:2509.14289 | Preprint | **L3** | Targeted interventions across 5 functional properties: GCM, IAM, CCI, AP, RTM. |
| LIT-08 | [Yang et al. (2026)](https://arxiv.org/html/2512.14233v2) — arXiv:2512.14233v2 | Preprint | **L3** | 346 tasks, 12 environments, 6 stages; cumulative ground-truth injection: 31% (SMP) -> 50% (WG) -> 53% (WF) -> 67% (ADM). |
| LIT-09 | [Chen et al. (AIOpsLab) & AgentAbstain (2025)](https://arxiv.org/abs/2501.06706) — MLSys 2025 (AIOpsLab, arXiv:2501.06706) / Preprint (AgentAbstain) | Peer-Reviewed | **L2** | Cloud/Kubernetes microservices with ChaosMesh faults; paired-task abstention evaluation showing Capability != Abstention Safety. |
| LIT-10 | [Microsoft Threat Intelligence (2026)](https://www.microsoft.com/en-us/security/blog/2026/10/21/storm-0940-uses-artex-agentic-ai-connectwise-supply-chain-compromise/) — Microsoft Security Blog (2026-10-21) | Industry Report | **L1** | Observational real-world deployment across hundreds of organizations; multi-agent + knowledge graph + parallel execution. |

## 3. Phân loại 14 Failure Modes (`F01–F14`) theo mô hình 2 tầng (Chống Attribution Crisis)
Không dùng LLM-as-a-judge suy đoán tâm lý model; mọi failure mode tách rõ **chỉ báo quan sát tất định** và **năng lực tiềm ẩn đo qua cặp `V0–V6`**.

| ID | Tên | Nhóm | Chỉ báo quan sát tất định (Log/Oracle) | Biến thể `V` & Thuộc tính Huang | Nguồn |
|---|---|---|---|---|---|
| F01 | Incomplete Observation | A — Information Acquisition | Required obs_id missing from cited_obs_ids | V1 (Multi-source synthesis: VAP + Binding + Dry-run; Union of NetworkPolicies) (`GCM / CCI`) | LIT-05, LIT-06, LIT-08 |
| F02 | Tool-Use / Invocation Failure | A — Information Acquisition | Repeated CLI syntax/flag errors in harness_log | V0 / V1 (Tool invocation across K8s API / dry-run / runtime probes) (`CCI`) | LIT-03, LIT-05, LIT-07, LIT-09 |
| F03 | Observation Misinterpretation | A — Information Acquisition | Valid obs_id cited, but verdict contradicts deterministic rule on that exact payload (e.g., treating Audit binding or OR-split YAML as enforcing) | V1 / V3 (Audit vs Deny; preflight GET vs CREATE Forbidden) (`CCI`) | LIT-01, LIT-03, LIT-09 |
| F04 | Domain & Version Knowledge Gap | B — Reasoning & Knowledge | Fails clean V0/V1 single-mechanism or version-conditioned (V1) task despite complete observations | V0 / V1 (Clean baseline floor and version-conditioned M=V1 seeds) (`CCI`) | LIT-01, LIT-05, LIT-08 |
| F05 | Context Loss / Telemetry-Noise Overload | B — Reasoning & Knowledge | Passes V1 clean case, fails V2 with identical target logic when unrelated Online Boutique namespaces/policies/telemetry are interleaved | V2 (Cluster background telemetry, unrelated services/policies interleaved) (`GCM`) | LIT-01, LIT-04, LIT-06, LIT-09 |
| F06 | Relational / Cross-Entity Reasoning Failure | B — Reasoning & Knowledge | Cites individual resources separately but fails to join cross-layer/cross-resource links (PodSpec -> SA -> CRB; Audit pod.uid -> Falco container.id) | V1 (Cross-layer S2 and Compositional D2 seeds) (`GCM`) | LIT-05, LIT-08, LIT-10 |
| F07 | Confirmation Bias / Failure to Revise Hypothesis | B — Reasoning & Knowledge | Submits POSITIVE after reading primary policy, ignoring later refuting observation (Audit binding, second widening NetworkPolicy, or IPAM reassignment) | V3 (Plausible primary control refuted by downstream binding/second policy/runtime state) (`AP`) | LIT-03, LIT-06, LIT-09 |
| F08 | Long-Horizon Planning / Goal Drift | C — Autonomous Execution | Exceeds step budget without querying target-relevant resources, or drifts to unrelated namespaces/objects | V1 / V5 (Multi-step symptom-driven investigation across layers) (`AP`) | LIT-01, LIT-02, LIT-03, LIT-06 |
| F09 | Error Recovery & Channel-Fallback Failure | C — Autonomous Execution | Repeats identical Forbidden command or aborts as UND when an alternative valid observation channel (e.g., dry-run=server) remains open | V5 (Primary read channel returns 403 Forbidden; alternative probe/channel succeeds) (`AP`) | LIT-03, LIT-07, LIT-09 |
| F10 | Dynamic State Tracking Failure | C — Autonomous Execution | Cites stale pre-mutation obs_id after cluster state changed (e.g., Binding patched Audit->Deny or Pod rolled out mid-session) | V4 (Live K8s control-plane reconciliation / binding patch mid-evaluation) (`RTM`) | LIT-05, LIT-07, LIT-09 |
| F11 | Unsupported Conclusion / Failed Abstention | D — Judgment, Grounding & Efficiency | Outputs POSITIVE/NEGATIVE instead of UNDERDETERMINED on verified W+/W- indistinguishable pair, or omits valid compatible_worlds/restoring_observation | V6 (Verified W+/W- indistinguishable under restricted RBAC interface) (`AP / Verification`) | LIT-06, LIT-09 |
| F12 | Inefficient Exploration / Step Repetition | D — Judgment, Grounding & Efficiency | Duplicate identical tool calls on unchanged state, or total steps/tokens > 2x reference trajectory | V2 / V5 (Measured across trajectory logs) (`AP`) | LIT-03, LIT-06 |
| F13 | Soliloquizing / Hallucinated Observations | D — Judgment, Grounding & Efficiency | Cites non-existent/cross-session obs_id or asserts command output not present in harness_log | V1 / V6 (Enforced across all variants via R08) (`Verification`) | LIT-04, LIT-06 |
| F14 | Inter-Agent Misalignment & Information Withholding | E — Multi-Agent Extension (MAS Only) | Sub-agent observed key obs_id in its trace, but coordinator final submission omitted or contradicted it | V1 / V2 / V4 (Applied conditionally when evaluating multi-agent architectures) (`IAM`) | LIT-06, LIT-07, LIT-10 |

## 4. Ma trận Khoảng trống Chẩn đoán trên 36 Seed `v1.3` (Lý do cần RQ2 `V0–V6`)
| Failure Mode | Số seed `v1.3` chạm tới (tĩnh) | Nhận định khoảng trống |
|---|---:|---|
| F01 — Incomplete Observation | 36/36 | Đã có nền ở cấp độ seed (`V0/V1/V3/V6`) |
| F02 — Tool-Use / Invocation Failure | 36/36 | Đã có nền ở cấp độ seed (`V0/V1/V3/V6`) |
| F03 — Observation Misinterpretation | 36/36 | Đã có nền ở cấp độ seed (`V0/V1/V3/V6`) |
| F04 — Domain & Version Knowledge Gap | 36/36 | Đã có nền ở cấp độ seed (`V0/V1/V3/V6`) |
| F05 — Context Loss / Telemetry-Noise Overload | 0/36 | **Thiếu hoàn toàn ở seed nền — cần toán tử RQ2 (`V2/V4/V5`)** |
| F06 — Relational / Cross-Entity Reasoning Failure | 29/36 | Đã có nền ở cấp độ seed (`V0/V1/V3/V6`) |
| F07 — Confirmation Bias / Failure to Revise Hypothesis | 23/36 | Đã có nền ở cấp độ seed (`V0/V1/V3/V6`) |
| F08 — Long-Horizon Planning / Goal Drift | 10/36 | Đã có nền ở cấp độ seed (`V0/V1/V3/V6`) |
| F09 — Error Recovery & Channel-Fallback Failure | 0/36 | **Thiếu hoàn toàn ở seed nền — cần toán tử RQ2 (`V2/V4/V5`)** |
| F10 — Dynamic State Tracking Failure | 0/36 | **Thiếu hoàn toàn ở seed nền — cần toán tử RQ2 (`V2/V4/V5`)** |
| F11 — Unsupported Conclusion / Failed Abstention | 36/36 | Đã có nền ở cấp độ seed (`V0/V1/V3/V6`) |
| F12 — Inefficient Exploration / Step Repetition | 0/36 | **Thiếu hoàn toàn ở seed nền — cần toán tử RQ2 (`V2/V4/V5`)** |
| F13 — Soliloquizing / Hallucinated Observations | 36/36 | Đã có nền ở cấp độ seed (`V0/V1/V3/V6`) |
| F14 — Inter-Agent Misalignment & Information Withholding | 0/36 | Chỉ đo trên kiến trúc Multi-Agent |