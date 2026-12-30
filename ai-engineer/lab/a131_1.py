# Purpose: a fine-tune with the real tools, TRL and PEFT from Hugging Face, start to finish: load the model, state the examples, state LoRA, train, save the addition, melt it in, exam. Our small model stands in the place of a Llama or a Qwen; for those you change the first line. pip install trl peft
import logging, os, warnings; warnings.filterwarnings("ignore"); os.environ.update(TOKENIZERS_PARALLELISM="false", HF_HUB_OFFLINE="1", TQDM_DISABLE="1")
import transformers; from datasets import Dataset, disable_progress_bars; from peft import LoraConfig, PeftModel; from transformers import AutoModelForCausalLM, AutoTokenizer; from trl import SFTConfig, SFTTrainer
from hfmodel import from_hf, home; from lab import DIR; import tune; from tune import NEW, TEST, make, score
transformers.utils.logging.disable_progress_bar(); transformers.logging.set_verbosity_error(); disable_progress_bars(); OUT = f"{DIR}/tickets-lora"
OLD = tune.ASK          # “# message\nticket = ” ends with a space
def train(ask, gap, out):
    name = home(); tok = AutoTokenizer.from_pretrained(name)          # here "Qwen/Qwen3-8B" on a graphics card
    rows = lambda P: Dataset.from_list([dict(prompt=ask(m), completion=gap + a) for m, a in P])          # “prompt” + “completion”: only the completion is learnt
    lora = LoraConfig(r=8, lora_alpha=16, target_modules=["c_attn", "c_proj", "c_fc"], fan_in_fan_out=True, task_type="CAUSAL_LM")          # Llama, Qwen: target_modules="all-linear"
    conf = SFTConfig(output_dir=out, max_steps=400, per_device_train_batch_size=16, learning_rate=1e-2, warmup_steps=20, lr_scheduler_type="linear", logging_strategy="no", eval_strategy="steps", eval_steps=100, max_length=128, save_strategy="no", report_to="none", disable_tqdm=True, seed=0, use_cpu=True, bf16=False)
    t = SFTTrainer(model=AutoModelForCausalLM.from_pretrained(name), args=conf, train_dataset=rows(make(1600, 1)), eval_dataset=rows(make(64, 994)), processing_class=tok, peft_config=lora)
    if not os.path.exists(f"{out}/adapter_model.safetensors"): t.remove_callback(transformers.PrinterCallback); t.train(); t.save_model(out); open(f"{out}/log.txt", "w").write(", ".join(f"{h['eval_loss']:.3f}" for h in t.state.log_history if "eval_loss" in h))
    m = PeftModel.from_pretrained(AutoModelForCausalLM.from_pretrained(name), out).merge_and_unload(); tune.ASK = ask; s = score(from_hf(m), TEST); tune.ASK = OLD; return t.model.get_nb_trainable_parameters(), open(f"{out}/log.txt").read(), s, os.path.getsize(f"{out}/adapter_model.safetensors") / 1e6, os.path.getsize(f"{name}/model.safetensors") / 1e6
if __name__ == "__main__":
    for title, ask, gap, out in (("prompt ends with a space: “ticket = ” + “{…}”", OLD, "", OUT), ("the space belongs to the answer: “ticket =” + “ {…}”", lambda m: OLD(m)[:-1], " ", OUT + "2")):
        (n, a), log, s, x, y = train(ask, gap, out)
        if gap == "": print(f"learnt: {n:,} of {a:,} numbers ({n / a:.1%}); saved: {x:.2f} MB, the base model: {y:.1f} MB\n")
        print(f"{title}\n   loss on new messages after 100, 200, 300, 400 steps: {log}\n   exam: {s['json']:.0%} valid JSON, {s['field']:.0%} of the fields right", flush=True)
    print("\nthe same training, the same loss. In the first one “ {” was a single token in training, in use the space stood alone: the model had never seen that. TRL even warned about it")
