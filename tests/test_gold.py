from unittest import TestCase

from gold.build import extract, select


class GoldTests(TestCase):
    def test_extraction_preserves_original_byte_range(self):
        words = " ".join(["prose"] * 42) + "."
        source = (
            '<body><pre>©\n[FR Doc No: 2024-00001]\n'
            f'    Proclamation 1 of January 1, 2024\n\n     {words}\n\n'
            f'     "{words}"\n\n     THE WHITE HOUSE,\n\n     {words}\n</pre></body>'
        ).encode()
        document = {"document_number": "2024-00001", "subtype": "Proclamation"}
        [(text, _, start, end)] = extract(source, document)
        self.assertEqual(text, words)
        self.assertEqual(source[start:end].decode().strip(), words)

    def test_cross_split_duplicate_keeps_test(self):
        words = [f"word{i}" for i in range(50)]
        def row(split):
            return {"id": split, "split": split, "stratum": "Proclamation",
                    "source": {"document_number": split}}
        pool = [(row("train"), words), (row("validation"), words[:-1] + ["edit"]), (row("test"), words)]
        selected, rejected = select(pool, "test-seed")
        self.assertEqual([item["split"] for item in selected], ["test"])
        self.assertEqual(rejected, {"exact": 1, "near": 1})
