# hfmodel.py: our own small language model in the format of the Hugging Face libraries, so that the real tools (TRL, PEFT) can work with it. Its construction is the same as GPT-2's. Used by page 131.
import os, torch
from transformers import GPT2Config, GPT2LMHeadModel, PreTrainedTokenizerFast
from lab import DIR
from tune import CTX, END, TOK, Net
HOME = f"{DIR}/tiny-hf"; ENDW = TOK.id_to_token(END)
def to_hf(m):
    c = GPT2Config(vocab_size=len(m.e), n_positions=CTX, n_embd=192, n_layer=4, n_head=4, activation_function="gelu", resid_pdrop=0., embd_pdrop=0., attn_pdrop=0., bos_token_id=None, eos_token_id=END, pad_token_id=END); h = GPT2LMHeadModel(c); T = h.transformer
    with torch.no_grad():
        T.wte.weight.copy_(m.e); T.wpe.weight.copy_(m.p)
        for l, (B, L) in enumerate(zip(T.h, m.L)):
            B.attn.c_attn.weight.copy_(torch.cat([L[n].full() for n in "qkv"]).T); B.attn.c_attn.bias.copy_(torch.cat([L[n].b for n in "qkv"]))
            for a, n in ((B.attn.c_proj, "o"), (B.mlp.c_fc, "up"), (B.mlp.c_proj, "down")): a.weight.copy_(L[n].full().T); a.bias.copy_(L[n].b)
            for a, i in ((B.ln_1, 4 * l), (B.ln_2, 4 * l + 2)): a.weight.copy_(m.N[i]); a.bias.copy_(m.N[i + 1])
        T.ln_f.weight.copy_(m.N[16]); T.ln_f.bias.copy_(m.N[17])
    return h.eval()
def from_hf(h):          # and back again, for our exam
    m, T = Net(), h.transformer
    with torch.no_grad():
        m.e.copy_(T.wte.weight); m.p.copy_(T.wpe.weight)
        for B, L in zip(T.h, m.L):
            for n, w, b in zip("qkv", B.attn.c_attn.weight.T.chunk(3), B.attn.c_attn.bias.chunk(3)): L[n].w.copy_(w); L[n].b.copy_(b)
            for a, n in ((B.attn.c_proj, "o"), (B.mlp.c_fc, "up"), (B.mlp.c_proj, "down")): L[n].w.copy_(a.weight.T); L[n].b.copy_(a.bias)
    return m
def tokenizer(): return PreTrainedTokenizerFast(tokenizer_object=TOK, eos_token=ENDW, pad_token=ENDW)
def home():          # the base model as a folder, as if downloaded
    if not os.path.exists(f"{HOME}/config.json"): to_hf(Net()).save_pretrained(HOME); tokenizer().save_pretrained(HOME)
    return HOME
if __name__ == "__main__":
    m, h = Net(), to_hf(Net()); x = torch.randint(0, 2000, (2, 50))
    with torch.no_grad(): print("largest difference between ours and the Hugging Face version:", f"{float((m(x) - h(x).logits).abs().max()):.1e}"); print(home(), os.listdir(home()))
