# Purpose: step 3: a feature with a design note. Build B35 had to copy a GGUF file's settings by hand; gguf-py already does it, but only inside a script that also copies the tensors. On a local copy of gguf-py: a small method GGUFWriter.add_fields_from, a test, the project's whole test suite and its flake8 settings, and the design note to post before any pull request.
import os, shutil, subprocess, sys, textwrap
OSS, OUT = "/home/claude/oss/llama.cpp", "/tmp/b36"; G = f"{OUT}/gguf-py"
shutil.rmtree(G, ignore_errors=True); shutil.copytree(f"{OSS}/gguf-py", G, ignore=shutil.ignore_patterns("__pycache__"))
ANCHOR = "    def remove_key(self, key: str) -> None:\n"
METHOD = '''    def add_fields_from(self, reader: GGUFReader, skip: Sequence[str] = ()) -> int:
        """Copy the key-value fields of an open GGUFReader, except those this writer adds itself.

        A field is also skipped if its name is in `skip`, or starts with an entry of `skip` that ends with ".".
        Returns how many fields were copied.
        """
        copied = 0
        for field in reader.fields.values():
            if field.name.startswith('GGUF.') or field.name == Keys.General.ARCHITECTURE:
                continue
            if any(field.name == s or (s.endswith('.') and field.name.startswith(s)) for s in skip):
                continue
            vtype = field.types[0]
            sub_type = field.types[-1] if vtype == GGUFValueType.ARRAY else None
            self.add_key_value(field.name, field.contents(), vtype, sub_type=sub_type)
            copied += 1
        return copied

'''
TEST = '''import numpy as np

from gguf import GGUFReader, GGUFValueType, GGUFWriter


def _source(path):
    w = GGUFWriter(path, "llama")
    w.add_string("general.name", "tiny")
    w.add_uint32("llama.block_count", 2)
    w.add_float32("llama.rope.freq_base", 10000.0)
    w.add_bool("tokenizer.ggml.add_bos_token", False)
    w.add_array("tokenizer.ggml.tokens", ["a", "b", "c"])
    w.add_array("tokenizer.ggml.token_type", [1, 1, 3])
    w.add_key_value("tokenizer.ggml.merges", [], GGUFValueType.ARRAY, sub_type=GGUFValueType.STRING)
    w.add_uint32("general.file_type", 15)
    w.add_string("quantize.imatrix.file", "x.dat")
    w.add_tensor("t", np.zeros((2, 4), dtype=np.float32))
    w.write_header_to_file()
    w.write_kv_data_to_file()
    w.write_tensors_to_file()
    w.close()


def test_add_fields_from_copies_all_types_and_skips(tmp_path):
    src, dst = tmp_path / "src.gguf", tmp_path / "dst.gguf"
    _source(src)
    r = GGUFReader(src)
    w = GGUFWriter(dst, "llama")
    n = w.add_fields_from(r, skip=("general.file_type", "quantize."))
    w.add_uint32("general.file_type", 1)
    w.add_tensor("t", np.ones((2, 4), dtype=np.float32))
    w.write_header_to_file()
    w.write_kv_data_to_file()
    w.write_tensors_to_file()
    w.close()
    a, b = r.fields, GGUFReader(dst).fields
    assert n == 7
    for k in ("general.name", "llama.block_count", "llama.rope.freq_base", "tokenizer.ggml.add_bos_token", "tokenizer.ggml.tokens", "tokenizer.ggml.token_type", "tokenizer.ggml.merges"):
        assert b[k].contents() == a[k].contents() and b[k].types == a[k].types
    assert b["general.file_type"].contents() == 1
    assert "quantize.imatrix.file" not in b
    assert b["general.architecture"].contents() == "llama"
    assert b["tokenizer.ggml.token_type"].types == [GGUFValueType.ARRAY, GGUFValueType.INT32]
    assert b["tokenizer.ggml.merges"].types == [GGUFValueType.ARRAY, GGUFValueType.STRING]
'''
p = f"{G}/gguf/gguf_writer.py"; s = open(p).read(); assert s.count(ANCHOR) == 1
s = s.replace("from typing import IO, Any, Callable, Sequence, Mapping\n", "from typing import IO, TYPE_CHECKING, Any, Callable, Sequence, Mapping\n", 1)
s = s.replace("from .quants import byteswap, quant_shape_from_byte_shape\n", "from .quants import byteswap, quant_shape_from_byte_shape\n\nif TYPE_CHECKING:\n    from .gguf_reader import GGUFReader\n", 1)
open(p, "w").write(s.replace(ANCHOR, METHOD + ANCHOR)); open(f"{G}/tests/test_gguf_writer_copy_fields.py", "w").write(TEST)
diff = subprocess.run(["git", "diff", "--no-index", "--stat", f"{OSS}/gguf-py/gguf/gguf_writer.py", p], capture_output=True, text=True).stdout.strip().splitlines()[-1]
env = dict(os.environ, PYTHONPATH=G)
run = lambda root: subprocess.run([sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", f"{root}/tests"], capture_output=True, text=True, env=dict(os.environ, PYTHONPATH=root, PYTHONDONTWRITEBYTECODE="1"), cwd=root).stdout.strip().splitlines()[-1]
before, tail = run(f"{OSS}/gguf-py"), run(G)
f = subprocess.run([sys.executable, "-m", "flake8", "--config", "/dev/stdin", p, f"{G}/tests/test_gguf_writer_copy_fields.py"], input=subprocess.run(["git", "-C", OSS, "show", "HEAD:.flake8"], capture_output=True, text=True).stdout, capture_output=True, text=True)
print(f"the change: {diff.strip()} (gguf/gguf_writer.py: one method, a typing-only import), plus 1 new test file")
print(f"gguf-py's whole test suite: before the change {before}; with it {tail}")
print(f"flake8 with llama.cpp's own settings: {'clean' if not f.stdout.strip() else f.stdout.strip()}")
chk = subprocess.run([sys.executable, "-c", "import sys; from gguf import GGUFReader, GGUFWriter; r = GGUFReader(sys.argv[1]); w = GGUFWriter('/tmp/b36/copy.gguf', 'qwen3'); print(w.add_fields_from(r, skip=('general.file_type', 'quantize.')))", f"{os.environ.get('LAB_MODELS', '/home/claude/models')}/qwen3-0.6b-q4.gguf"], capture_output=True, text=True, env=env)
print(f"on the real Qwen3 file: {chk.stdout.strip()} fields copied in one call; in build B35 that was a hand-written loop that had to know which fields to skip and that arrays need their sub-type")
note = textwrap.dedent(f"""\
    # Proposal: GGUFWriter.add_fields_from(reader, skip=())

    **Problem.** Tools that rewrite a GGUF file with new tensors (merging a LoRA adapter, re-quantizing, renaming tensors) must copy every key-value field from the old file. gguf-py can do this only inside `gguf_new_metadata.copy_with_new_metadata`, a script function that also copies the tensors and closes the writer, so callers write their own loop and must remember that arrays need their sub-type.

    **Proposal.** One method on `GGUFWriter`: copy all fields of an open `GGUFReader` except `GGUF.*` and `general.architecture` (the writer adds those), and any name, or name prefix ending in ".", listed in `skip`. It returns the number copied. No new dependency; the reader import is for typing only.

    **Not in this change.** The script keeps its own loop, so its behaviour can't change; using the method there could be a later, separate change if maintainers want it.

    **Alternatives.** (1) Do nothing: every caller keeps its own loop. (2) Split the script function in two: touches a command-line tool people use. (3) A free function in `utility.py`: works, but the writer already owns `add_key_value`.

    **Tests.** A new test writes a file with string, integer, float, bool and three array fields (one of them empty), copies it with a name and a prefix skipped, and checks types and values. The existing suite passes: {tail}.

    **Questions for maintainers.** Is a method on the writer the right place? Should `skip` take prefixes, or exact names only?
    """)
open(f"{OUT}/DESIGN.md", "w").write(note); print(f"\ndesign note: {len(note.split())} words, {OUT}/DESIGN.md; to be posted as an issue first, as the project's own rules ask for new patterns")
