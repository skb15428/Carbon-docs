# Purpose: can you train knowledge into a model? A small transformer learns the prices of 300 invented products by fine-tuning. Then five questions: the same wording, a new wording, backwards ("which one costs 740?"), a product it has never seen, and what happens to the rest when 15 prices change?
import torch, torch.nn as nn, torch.nn.functional as F
torch.manual_seed(0); torch.set_num_threads(2); N, NEW, PRICES = 300, 100, 500; W = 60                                              # token numbers: 60 words, then products, then prices
prod = lambda i: W + i; price = lambda p: W + N + NEW + p; WORDS = torch.randint(0, W, (6, 7)); WORDS[5, 0] = 59; truth = torch.randperm(PRICES)[:N + NEW]     # five wordings for "what does X cost?", number 5 asks backwards: "which one costs Y?"
def ask(i, w, t): x = WORDS[w].repeat(len(i), 1); x[:, 4] = prod(i) if w < 5 else price(t[i]); return x, price(t[i]) if w < 5 else prod(i)
class Net(nn.Module):
    def __init__(s, d=128): super().__init__(); s.e = nn.Embedding(W + N + NEW + PRICES, d); s.p = nn.Parameter(torch.randn(7, d) * .02); s.b = nn.TransformerEncoder(nn.TransformerEncoderLayer(d, 4, 4 * d, 0., "gelu", batch_first=True, norm_first=True), 2, enable_nested_tensor=False); s.o = nn.Linear(d, W + N + NEW + PRICES)
    def forward(s, x): return s.o(s.b(s.e(x) + s.p)[:, -1])
def train(net, data, steps, lr=1e-3):
    x, y = (torch.cat(z) for z in zip(*data)); opt = torch.optim.AdamW(net.parameters(), lr, weight_decay=.01)
    for _ in range(steps): j = torch.randint(0, len(x), (256,)); loss = F.cross_entropy(net(x[j]), y[j]); opt.zero_grad(); loss.backward(); opt.step()
def right(net, i, w, t):
    with torch.no_grad(): x, y = ask(i, w, t); g = net(x).argmax(1); return (g == y).float().mean().item()
A, B = torch.arange(200), torch.arange(200, 300); net = Net()     # A: never seen in wording 4 and never backwards; B: seen in every way, so that the model knows the kind of question
train(net, [ask(A, w, truth) for w in range(4)] + [ask(B, w, truth) for w in range(6)], 1500)
print("fine-tuned on 300 prices:"); print(f"  same wording          {right(net, A, 0, truth):4.0%} right\n  a new wording         {right(net, A, 4, truth):4.0%}\n  backwards             {right(net, A, 5, truth):4.0%}")
U = torch.arange(300, 400)
with torch.no_grad(): p = net(ask(U, 0, truth)[0]).softmax(1); isprice = p.argmax(1) >= price(0); print(f"  unknown products      {right(net, U, 0, truth):4.0%}, but in {isprice.float().mean():.0%} of the cases it names a price, with {p.max(1).values.mean():.0%} certainty on average")
C, rest = A[:15], A[15:]; changed = truth.clone(); changed[C] = (truth[C] + 17) % PRICES
print("\n15 prices change, trained only with the new ones:")
for steps in (5, 20, 100, 400): n2 = Net(); n2.load_state_dict(net.state_dict()); torch.manual_seed(1); train(n2, [ask(C, w, changed) for w in range(4)], steps); print(f"  {steps:3} steps: new prices {right(n2, C, 0, changed):4.0%}, all the others {right(n2, rest, 0, changed):4.0%}")
