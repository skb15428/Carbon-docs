# Purpose: the finished helper from Python for streams: it holds back half letters by itself. And what a family smiley consists of.
import codecs
d = codecs.getincrementaldecoder("utf8")(errors="replace")
print([d.decode(bytes([b])) for b in "₹🙂a".encode()])
print("a stream that breaks off in the middle:", repr(d.decode(b"\xf0\x9f")), "then at the end", repr(d.decode(b"", final=True)))
f = "👨‍👩‍👧"; print(f, "is", len(f), "signs and", len(f.encode()), "bytes:", " ".join(hex(ord(c)) for c in f))
print("the first 3 bytes of 'a₹b':", "a₹b".encode()[:3].decode("utf8", "replace"), "(cut in the middle)")
