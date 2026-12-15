from pathlib import Path
from hashlib import sha256
from urllib.request import urlretrieve
import sys

MODELS = {
    "all-MiniLM-L6-v2": (
        "1110a243fdf4706b3f48f1d95db1a4f5529b4d41",
        "6fd5d72fe4589f189f8ebc006442dbb529bb7ce38f8082112682524616046452",
        "be50c3628f2bf5bb5e3a7f17b1f74611b2561a3a27eeab05e5aa30f411572037",
    ),
    "paraphrase-MiniLM-L3-v2": (
        "4ca70771034acceecb2e72475f72050fcdde4ddc",
        "84007b609c7a626b0adf825b1e36b839e705cd5995b4865b6e6696541d0a6350",
        "a9576e4dadfe7f78f071a1c00ba6902cc83ec6ed7e9b590ee974950bd4d54393",
    ),
}


def paths(root, name, download=False):
    rev, *hashes = MODELS[name]
    folder = Path(root) / name
    if download:
        folder.mkdir(parents=True, exist_ok=True)
    for file, expected in zip(["onnx/model.onnx", "tokenizer.json"], hashes):
        path = folder / Path(file).name
        if download and not path.exists():
            urlretrieve(
                f"https://huggingface.co/sentence-transformers/{name}/resolve/{rev}/{file}",
                path,
            )
        if sha256(path.read_bytes()).hexdigest() != expected:
            raise ValueError(file)
        yield str(path)


class Encoder:
    def __init__(self, root, name):
        import onnxruntime as ort
        from tokenizers import Tokenizer

        model, tok = paths(root, name)
        self.tok = Tokenizer.from_file(tok)
        self.tok.enable_padding()
        self.tok.enable_truncation(max_length=128)
        opts = ort.SessionOptions()
        opts.intra_op_num_threads = 1
        self.session = ort.InferenceSession(
            model, opts, providers=["CPUExecutionProvider"]
        )

    def __call__(self, texts):
        import numpy as np

        batch = self.tok.encode_batch(texts)
        data = {
            k: np.array([getattr(x, a) for x in batch], dtype=np.int64)
            for k, a in [
                ("input_ids", "ids"),
                ("attention_mask", "attention_mask"),
                ("token_type_ids", "type_ids"),
            ]
        }
        h = self.session.run(
            None, {k.name: data[k.name] for k in self.session.get_inputs()}
        )[0]
        v = (h * data["attention_mask"][:, :, None]).sum(axis=1)
        return v / np.maximum(1e-9, np.linalg.norm(v, axis=1, keepdims=True))


if __name__ == "__main__":
    for name in MODELS:
        print(list(paths(sys.argv[1], name, True)))
