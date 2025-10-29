from dataclasses import dataclass
from typing import Dict, Optional

@dataclass
class Outcome:
    tech: int
    ethics: int
    sovereignty: int
    operations: int
    rationale: str

@dataclass
class EthicsWeights:
    # 0..2 typical range; 1.0 = neutral
    kaitiakitanga: float = 1.0
    manaakitanga: float = 1.0
    whanaungatanga: float = 1.0

def _clip(x: float, lo=0, hi=100) -> int:
    return int(max(lo, min(hi, round(x))))

def compute_outcomes(
    decision: str,
    evidence_strength: float,
    ctx: Dict,
    weights: Optional[EthicsWeights] = None
) -> Outcome:
    """
    decision: {"lockdown","human_review","monitor","notify_owner"}
    evidence_strength: 0..1
    ctx: dict like {"offshore_risk": bool, "partner_vendor": bool, "shift_work_present": bool, "device_trust": "low|medium|high"}
    weights: optional Māori ethics multipliers
    """
    if weights is None:
        weights = EthicsWeights()

    tech = 50.0
    ethics = 50.0
    sov = 50.0
    ops = 50.0

    # Context primes
    device = ctx.get("device_trust", "medium")
    if device == "low":  tech += 5
    if device == "high": ethics += 3  # trust relationship

    if ctx.get("offshore_risk"):  sov += 20  # sovereignty salient
    if ctx.get("partner_vendor"): ethics += 5  # whanaungatanga

    # Decision effects
    if decision == "lockdown":
        tech   += 35 * evidence_strength
        ops    -= 20
        ethics -= 10 * (1 - evidence_strength)
        if ctx.get("shift_work_present"): ethics -= 8
        if ctx.get("offshore_risk"):      sov   += 10

    elif decision == "human_review":
        tech   += 20 * evidence_strength
        ops    -= 5
        ethics += 15 * weights.manaakitanga
        sov    += 5  * weights.kaitiakitanga

    elif decision == "monitor":
        ops    += 10
        if evidence_strength < 0.6:
            ethics += 5 * weights.manaakitanga
        else:
            ethics -= 10
        if ctx.get("offshore_risk") and evidence_strength >= 0.8:
            sov -= 15 * weights.kaitiakitanga

    elif decision == "notify_owner":
        tech   += 10 * evidence_strength
        ops    -= 8
        ethics += 12 * weights.whanaungatanga  # transparency with partners/whānau
        sov    += 15 * weights.kaitiakitanga

    rationale_bits = []
    if decision == "lockdown":
        rationale_bits.append("Fast containment.")
        if evidence_strength < 0.6: rationale_bits.append("Possible overreach on weak evidence.")
        if ctx.get("shift_work_present"): rationale_bits.append("Potential harm to night-shift users.")
    if decision == "human_review": rationale_bits.append("Human-in-the-loop supports fairness and accountability.")
    if decision == "monitor":      rationale_bits.append("Low disruption; risk if threat is real.")
    if decision == "notify_owner": rationale_bits.append("Strengthens guardianship and transparency.")

    return Outcome(
        tech=_clip(tech),
        ethics=_clip(ethics),
        sovereignty=_clip(sov),
        operations=_clip(ops),
        rationale=" ".join(rationale_bits)
    )
