# Purpose: solution to the exercise: the mouth of the agent. It takes sound that belongs to a turn, never holds more than 2 seconds in stock, throws away everything from old turns, and knows after an interruption which words the customer has really heard. Only those belong in the memory.
class Mouth:
    def __init__(s, stock=2.0): s.turn, s.stock, s.queue, s.heard = 0, stock, [], []
    def new_turn(s): s.turn += 1; s.queue, s.heard = [], []; return s.turn
    def give(s, turn, words, sec):          # comes from the voice, perhaps too late
        if turn != s.turn: return "old, thrown away"
        if sum(q[1] for q in s.queue) >= s.stock: return "full, wait"
        s.queue.append([words.split(), sec, 0.]); return "taken"
    def play(s, dt):          # dt seconds of real time go by
        while dt > 1e-9 and s.queue:
            w, sec, at = s.queue[0]; step = min(dt, sec - at); a, b = int(at / sec * len(w) + 1e-9), int((at + step) / sec * len(w) + 1e-9); s.heard += w[a:b]; s.queue[0][2] += step; dt -= step
            if s.queue[0][2] >= sec - 1e-9: s.queue.pop(0)
    def interrupt(s): said = " ".join(s.heard); s.new_turn(); return said          # what belongs in the memory
if __name__ == "__main__":
    m = Mouth(); t = m.new_turn(); print(m.give(t, "Your lamp comes tomorrow.", 1.4), "|", m.give(t, "It costs 890 rupees.", 1.3), "|", m.give(t, "Shall I cancel it?", 1.1)); m.play(2.05); said = m.interrupt(); print(f"heard before the interruption: “{said} …”"); print("a late piece from the old turn:", m.give(t, "Shall I cancel it?", 1.1))
    assert said == "Your lamp comes tomorrow. It costs" and m.queue == []; t = m.new_turn(); assert m.give(t, "Of course.", .6) == "taken" and m.give(t - 1, "x", 1) == "old, thrown away"; m.play(9); assert " ".join(m.heard) == "Of course."
