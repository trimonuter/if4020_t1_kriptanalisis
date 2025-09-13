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

    def write_frequencies(self, filename: str):
        with open(filename, 'w') as f:
            f.write("Character Frequencies:\n")
            for char, freq in self.char_freq.items():
                f.write(f"{char}: {freq:.2f}\n")

            f.write("\nBigram Frequencies:\n")
            bg = 0
            for bigram, freq in self.bigram_freq.items():
                if bg < 16:
                    f.write(f"{bigram}: {freq:.2f}\n")
                    bg += 1

            tg = 0
            f.write("\nTrigram Frequencies:\n")
            for trigram, freq in self.trigram_freq.items():
                if tg < 10:
                    f.write(f"{trigram}: {freq:.2f}\n")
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
        # self.freq_counter.write_frequencies('frequencies.txt')
    
    def init_sub_table(self):
        self.get_frequencies()
        
        # dapatkan tabel awal la, per letter cik
        cipher_chars = list(self.freq_counter.char_freq.keys())
        eng_chars = list(self.freq_eng.letter_freq_sorted.keys())
        self.sub_table = {c: e.lower() for c, e in zip(cipher_chars, eng_chars)}

        # baguskan dengan bigram dan trigram rek
        # bg = 0
        # for bigram in self.freq_counter.bigram_freq.keys():
        #     if bg >= 2: break
            
        #     ref_bigram = list(self.freq_eng.bigram_freq.keys())[bg]
        #     self.sub_table[bigram[0]] = ref_bigram[0].lower()
        #     self.sub_table[bigram[1]] = ref_bigram[1].lower()
        #     bg += 1

        # tg = 0
        # for trigram in self.freq_counter.trigram_freq.keys():
        #     if tg >= 2: break
            
        #     ref_trigram = list(self.freq_eng.trigram_freq.keys())[tg]
        #     self.sub_table[trigram[0]] = ref_trigram[0].lower()
        #     self.sub_table[trigram[1]] = ref_trigram[1].lower()
        #     self.sub_table[trigram[2]] = ref_trigram[2].lower()
        #     tg += 1

    def calc_chi_squared(self, text: str) -> float:
        frequency = defaultdict(int)
        for char in text:
            if char.isalpha():
                frequency[char] += 1
        total_chars = sum(frequency.values())
        
        chi_squared = 0.0
        for char, expected_freq in self.freq_eng.letter_freq_sorted.items():
            observed = frequency.get(char.lower(), 0)
            expected = (expected_freq / 100) * total_chars
            if expected > 0:
                chi_squared += ((observed - expected) ** 2) / expected
        return chi_squared
        
    def solve(self, max_iter=10000, initial_temp=5.0, cooling_rate=0.999):
        import math
        self.init_sub_table()
        best_decryption = self.apply_sub()
        best_chi_squared = self.calc_chi_squared(best_decryption)
        current_sub_table = self.sub_table.copy()
        current_chi_squared = best_chi_squared
        temperature = initial_temp

        for i in range(max_iter):
            if (i+1) % 100 == 0:
                print(f"Iteration {i+1}, Best Chi-Squared: {best_chi_squared:.2f}, Temp: {temperature:.4f}")
            letters = list(current_sub_table.keys())
            a, b = random.sample(letters, 2)
            # Swap in a copy
            new_sub_table = current_sub_table.copy()
            new_sub_table[a], new_sub_table[b] = new_sub_table[b], new_sub_table[a]
            # Apply and score
            self.sub_table = new_sub_table
            new_decryption = self.apply_sub()
            new_chi_squared = self.calc_chi_squared(new_decryption)

            delta = new_chi_squared - current_chi_squared
            accept = False
            if delta < 0:
                accept = True
            else:
                prob = math.exp(-delta / temperature) if temperature > 0 else 0
                if random.random() < prob:
                    accept = True

            if accept:
                current_sub_table = new_sub_table
                current_chi_squared = new_chi_squared
                if new_chi_squared < best_chi_squared:
                    best_decryption = new_decryption
                    best_chi_squared = new_chi_squared
            # else: do not update current_sub_table

            temperature *= cooling_rate

        self.sub_table = current_sub_table
        return best_decryption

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

# solver.get_frequencies()
# solver.init_sub_table()

# solver.write_decrypted(f'decrypted_{filename}.txt')

solver.solve()
solver.write_decrypted(f'decrypted_{filename}.txt')
# for k, v in solver.sub_table.items():
#     print(f"{k} -> {v}")