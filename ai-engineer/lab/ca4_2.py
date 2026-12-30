# Purpose: 40 hits from the search, but the model should only read a few good passages. We choose by relevance alone, then by relevance and “is that new to me?”. Ten hits often tell the same agency story.
import numpy as np
from lab import embed, rerank
Q = "Why did train tickets in India get more expensive in 2026?"
P = [("newsA", "Indian Railways raised fares in 2026 to cover rising costs for energy and staff."), ("newsB", "Railway fares went up in 2026 because of higher energy and staff costs, the ministry said."), ("newsC", "The ministry said fares had to rise in 2026 as energy and staff became dearer."), ("newsD", "Fares for trains rose in 2026, the railways cited staff and energy costs."), ("ministry", "Train tickets got more expensive in 2026 only for journeys above 215 km; suburban trains and season tickets are exempt."), ("think tank", "Why fares rose: tickets cover only about half of the cost of a journey, and in 2026 freight could no longer pay for the rest."), ("blog", "I love travelling by train, the tea is great."), ("shop", "Buy cheap train tickets online now, best offers!"), ("opposition", "Critics say tickets got more expensive in 2026 because the railways run too many empty trains."), ("wiki", "Indian Railways carries more than 20 million passengers a day.")]
def pick(k=4, new=0.):          # new: how much a passage loses that resembles one already chosen
    T = [t for _, t in P]; s = rerank(Q, T); s = (s - s.min()) / (s.max() - s.min()); s[s < .4] = -1; V = embed(T); got = []
    while len(got) < k: v = [-9 if i in got else s[i] - new * max((float(V[i] @ V[j]) for j in got), default=0) for i in range(len(T))]; got.append(int(np.argmax(v)))
    return got
if __name__ == "__main__":
    print(f"“{Q}”"); [print(f"\n{n}:\n" + "\n".join(f"   {P[i][0]:11} {P[i][1][:88]}" for i in pick(new=w))) for n, w in (("only relevance", 0.), ("relevance, minus what's already known", .9))]
