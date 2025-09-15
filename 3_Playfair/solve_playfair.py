from collections import defaultdict

class FrequencyCounter:
    bigram_freq: dict[str, float] = {}
    bigram_eng_freq: dict[str, float] = {
        "th": 3.56,
        "he": 3.07,
        "in": 2.43,
        "er": 2.05,
        "an": 1.99,
        "re": 1.85,
        "on": 1.76,
        "at": 1.49,
        "en": 1.45,
        "nd": 1.35,
        "ti": 1.34,
        "es": 1.34,
        "or": 1.28,
        "of": 1.20,
        "ed": 1.17,
        "is": 1.13,
    }

# reSIKRered
# re[a-zA-Z]{4}er

    def count_frequencies(self, text: str):
        bigram_count = defaultdict(int)

        for i in range(len(text) - 1):
            bigram = text[i:i+2]
            if all(c.isalpha() for c in bigram):
                bigram_count[bigram] += 1

        total_bigrams = sum(bigram_count.values())

        self.bigram_freq = dict(sorted(((bigram, count / total_bigrams * 100) for bigram, count in bigram_count.items()), key=lambda item: item[1], reverse=True))

    def write_frequencies(self, filename: str, mapping: dict[str, str] = None):
        with open(filename, 'w') as f:
            bg = 0
            for bigram, freq in self.bigram_freq.items():
                if bg < 25:
                    f.write(f"{bigram}: {freq:.2f}")
                    if mapping and bigram in mapping:
                        f.write(f"\t-> {mapping[bigram]}")
                    f.write("\n")
                    bg += 1

class Solver:
    sub_table: dict[str, str] = {}
    def __init__(self):
        self.freq_counter = FrequencyCounter()
        
    def load_ciphertext(self, filepath):
        with open(filepath, 'r') as file:
            self.ciphertext = file.read().strip()
        self.ciphertext = ''.join(filter(str.isalpha, self.ciphertext)).upper()

    def get_frequencies(self):
        self.freq_counter.count_frequencies(self.ciphertext)
        self.freq_counter.write_frequencies('frequencies.txt')

    def init_sub_table(self):
        self.get_frequencies()

        cipher_bigrams = list(self.freq_counter.bigram_freq.keys())
        eng_bigrams = list(self.freq_counter.bigram_eng_freq.keys())

        bg = 0
        for cb, eb in zip(cipher_bigrams, eng_bigrams):
            if bg >= 3: break

            self.sub_table[cb] = eb.lower()
            bg += 1

    def set_freq_table(self, freq_table: dict[str, str]):
        self.sub_table = freq_table

    def apply_sub(self) -> str:
        c = self.ciphertext
        decrypted = ''.join(self.sub_table.get(c[i:i+2], c[i:i+2]) for i in range(0, len(c), 2))

        return decrypted
    
    def write_decrypted(self, filename: str):
        decrypted_text = self.apply_sub()
        with open(filename, 'w') as f:
            f.write(decrypted_text)

solver = Solver()

filename = 'cipher.txt'
solver.load_ciphertext(filename)

solver.get_frequencies()
solver.init_sub_table()

# print("{")
# for k, v in solver.sub_table.items():
#     print(f"\t'{k}': '{v}',")
# print("}")

# freq_table = {
#     'HE': 'th',
#     'EH': 'ht',
#     'FH': 'er',
#     'HF': 're',
#     'TH': 'ed',
#     'HT': 'de',
#     'ED': 'he',
#     'DE': 'eh',
# }
freq_table = {
    'HE': 'th',
    'EH': 'ht',
    'FH': 'er',
    'HF': 're',
    'ED': 'he',
    'DE': 'eh',
    'YL': 'ti',
    'LY': 'it',
    'CU': 'on',
    'UC': 'no',
    'BY': 'me',
    'YB': 'em',
    'OT': 'nt',
    'TO': 'tn',
}
solver.set_freq_table(freq_table)

solver.freq_counter.write_frequencies('frequencies_mapped.txt', mapping=solver.sub_table)
solver.write_decrypted(f'decrypted_{filename}')