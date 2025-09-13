from collections import defaultdict
import random

class EnglishNGramFrequency:
    def __init__(self):
        self.letter_freq_sorted: dict[str, float] = {
            "E": 12.70,
            "T": 9.06,
            "A": 8.17,
            "O": 7.51,
            "I": 6.97,
            "N": 6.75,
            "S": 6.33,
            "H": 6.09,
            "R": 5.99,
            "D": 4.25,
            "L": 4.03,
            "C": 2.78,
            "U": 2.76,
            "M": 2.41,
            "W": 2.36,
            "F": 2.23,
            "G": 2.02,
            "Y": 1.97,
            "P": 1.93,
            "B": 1.49,
            "V": 0.98,
            "K": 0.77,
            "J": 0.15,
            "X": 0.15,
            "Q": 0.10,
            "Z": 0.07
        }

        self.bigram_freq: dict[str, float] = {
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

        self.trigram_freq: dict[str, float] = {
            "the": 1.81,
            "and": 0.73,
            "ing": 0.72,
            "ent": 0.42,
            "ion": 0.42,
            "tio": 0.31,
            "tha": 0.33,
            "for": 0.25,
            "nde": 0.20,
            "has": 0.19,
        }

        self.alphabet = 'abcdefghijklmnopqrstuvwxyz'

class FrequencyCounter:
    char_freq: dict[str, float] = {}
    bigram_freq: dict[str, float] = {}
    trigram_freq: dict[str, float] = {}

    def count_frequencies(self, text: str):
        char_count = defaultdict(int)
        bigram_count = defaultdict(int)
        trigram_count = defaultdict(int)

        for i in range(len(text)):
            char = text[i]
            if char.isalpha():
                char_count[char] += 1

        for i in range(len(text) - 1):
            bigram = text[i:i+2]
            if all(c.isalpha() for c in bigram):
                bigram_count[bigram] += 1

        for i in range(len(text) - 2):
            trigram = text[i:i+3]
            if all(c.isalpha() for c in trigram):
                trigram_count[trigram] += 1

        total_chars = sum(char_count.values())
        total_bigrams = sum(bigram_count.values())
        total_trigrams = sum(trigram_count.values())

        self.char_freq = dict(sorted(((char, count / total_chars * 100) for char, count in char_count.items()), key=lambda item: item[1], reverse=True))
        self.bigram_freq = dict(sorted(((bigram, count / total_bigrams * 100) for bigram, count in bigram_count.items()), key=lambda item: item[1], reverse=True))
        self.trigram_freq = dict(sorted(((trigram, count / total_trigrams * 100) for trigram, count in trigram_count.items()), key=lambda item: item[1], reverse=True))

    def write_frequencies(self, filename: str, mapping: dict[str, str] = None):
        with open(filename, 'w') as f:
            f.write("Character Frequencies:\n")
            for char, freq in self.char_freq.items():
                f.write(f"{char}: {freq:05.2f}")
                if mapping and char in mapping:
                    f.write(f"\t-> {mapping[char]}")
                f.write("\n")

            f.write("\nBigram Frequencies:\n")
            bg = 0
            for bigram, freq in self.bigram_freq.items():
                if bg < 25:
                    f.write(f"{bigram}: {freq:.2f}")
                    if mapping and (bigram[0] in mapping or bigram[1] in mapping):
                        f.write("\t-> ")
                        f.write(mapping[bigram[0]] if bigram[0] in mapping else '?')
                        f.write(mapping[bigram[1]] if bigram[1] in mapping else '?')
                    f.write("\n")
                    bg += 1

            tg = 0
            f.write("\nTrigram Frequencies:\n")
            for trigram, freq in self.trigram_freq.items():
                if tg < 25:
                    f.write(f"{trigram}: {freq:.2f}")
                    if mapping and (trigram[0] in mapping or trigram[1] in mapping or trigram[2] in mapping):
                        f.write("\t-> ")
                        f.write(mapping[trigram[0]] if trigram[0] in mapping else '?')
                        f.write(mapping[trigram[1]] if trigram[1] in mapping else '?')
                        f.write(mapping[trigram[2]] if trigram[2] in mapping else '?')
                    f.write("\n")
                    tg += 1

class Solver:
    sub_table: dict[str, str] = {}

    def __init__(self):
        self.freq_eng = EnglishNGramFrequency()

    def load_ciphertext(self, filepath: str):
        with open(filepath, 'r') as file:
            self.ciphertext = file.read().strip()
        self.ciphertext = ''.join(filter(str.isalpha, self.ciphertext)).upper()
    
    def get_frequencies(self):
        self.freq_counter = FrequencyCounter()
        self.freq_counter.count_frequencies(self.ciphertext)
        self.freq_counter.write_frequencies('frequencies.txt')
    
    def init_sub_table(self):
        self.get_frequencies()
        
        # dapatkan tabel awal la, per letter cik
        cipher_chars = list(self.freq_counter.char_freq.keys())
        eng_chars = list(self.freq_eng.letter_freq_sorted.keys())
        l = 0
        for c, e in zip(cipher_chars, eng_chars):
            if l >= 3: break
            
            if c not in self.sub_table:
                self.sub_table[c] = e.lower()
                l += 1

        # baguskan dengan bigram dan trigram rek
        bg = 0
        for bigram in self.freq_counter.bigram_freq.keys():
            if bg >= 3: break
            
            ref_bigram = list(self.freq_eng.bigram_freq.keys())[bg]
            if bigram[0] not in self.sub_table.keys():
                self.sub_table[bigram[0]] = ref_bigram[0].lower()
            if bigram[1] not in self.sub_table.keys():
                self.sub_table[bigram[1]] = ref_bigram[1].lower()
            bg += 1

        tg = 0
        for trigram in self.freq_counter.trigram_freq.keys():
            if tg >= 3: break
            
            ref_trigram = list(self.freq_eng.trigram_freq.keys())[tg]
            if trigram[0] not in self.sub_table.keys():
                self.sub_table[trigram[0]] = ref_trigram[0].lower()
            if trigram[1] not in self.sub_table.keys():
                self.sub_table[trigram[1]] = ref_trigram[1].lower()
            if trigram[2] not in self.sub_table.keys():
                self.sub_table[trigram[2]] = ref_trigram[2].lower()
            tg += 1

    def set_freq_table(self, freq_table: dict[str, str]):
        self.sub_table = freq_table

    def apply_sub(self) -> str:
        decrypted = ''.join(self.sub_table.get(c, c) for c in self.ciphertext)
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

freq_table = {
    'A': 'e',
    'T': 't',
    'I': 'a',
    'Q': 'h',
    'G': 'r',
    'P': 'i',
    'J': 'n',
    'X': 'g',
    'V': 'o',
    'F': 'w',
    'H': 's',
    'Y': 'c',
    'N': 'm',
    'M': 'd',
    'K': 'f',
    'C': 'p',
    'D': 'l',
    'B': 'x',
    'U': 'u',
    'L': 'k',
    'R': 'y',
    'O': 'v',
    'Z': 'b',
    'E': 'j',
    'S': 'z',
    'W': 'q'
}
solver.set_freq_table(freq_table)
solver.freq_counter.write_frequencies('frequencies_mapped.txt', mapping=solver.sub_table)

solver.write_decrypted(f'decrypted_{filename}')