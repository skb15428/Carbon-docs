# Purpose: solution to the exercise: the group loss by hand, the marks for a search (first place, among the first four, MRR), and a gate that only lets the new search model through if it gains with in-house words and loses hardly anything otherwise.
import numpy as np
def group_loss(Q, P, tau=.05):          # row i of Q belongs to row i of P; all the other rows are the wrong ones
    S = Q @ P.T / tau; S = S - S.max(1, keepdims=True); return float(np.mean(np.log(np.exp(S).sum(1)) - np.diag(S)))
def marks(R, want, k=4): at = [next((i for i, x in enumerate(r) if x in w), None) for r, w in zip(R, want)]; return dict(first=np.mean([a == 0 for a in at]), among=np.mean([a is not None and a < k for a in at]), mrr=np.mean([0 if a is None else 1 / (a + 1) for a in at]))
def gate(old, new, gain=.20, loss=.03):          # {exam: share in first place}
    why = [f"{e}: {old[e]:.0%} → {new[e]:.0%}" for e in old if (new[e] < old[e] + gain if e.startswith("in-house") else new[e] < old[e] - loss)]; return ("through", []) if not why else ("stays outside", why)
if __name__ == "__main__":
    e = np.eye(4); print("four questions, everything perfect:", round(group_loss(e, e), 4), "| all alike:", round(group_loss(np.ones((4, 4)) / 2, np.ones((4, 4)) / 2), 3), "= ln 4 | each beside its neighbour:", round(group_loss(e, np.roll(e, 1, 0)), 1)); print("marks:", {k: round(float(v), 2) for k, v in marks([["a", "b"], ["c", "a"], ["x", "y"]], [{"a"}, {"a"}, {"a"}]).items()})
    old = {"in-house words": .20, "ordinary questions": .80}; print("30 steps:           ", gate(old, {"in-house words": .97, "ordinary questions": .71})); print("40 steps, 309 pairs:", gate(old, {"in-house words": .82, "ordinary questions": .78}))
    assert abs(group_loss(np.ones((4, 4)) / 2, np.ones((4, 4)) / 2) - np.log(4)) < 1e-9 and gate(old, {"in-house words": .82, "ordinary questions": .78})[0] == "through"
