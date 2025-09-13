from collections import defaultdict
from math import isqrt

class NGram:
    def __init__(self, text, lastSeenIndex):
        self.text = text
        self.lastSeenIndex = lastSeenIndex
        self.distances = []
    
    def newNGramSeen(self, index):
        self.distances.append(index - self.lastSeenIndex)
        self.lastSeenIndex = index

class Factorizer:
    @staticmethod
    def get_factors(n: int) -> set[int]:
        factors = set()
        for i in range(1, isqrt(n) + 1):
            if n % i == 0:
                factors.add(i)
                factors.add(n // i)
        return factors

    @staticmethod
    def rank_common_factors(numbers: list[int]) -> dict[int, int]:
        factor_count = defaultdict(int)
        for number in numbers:
            factors = Factorizer.get_factors(number)
            for factor in factors:
                factor_count[factor] += 1
        sorted_factors = dict(sorted(factor_count.items(), key=lambda item: item[1], reverse=True))
        return sorted_factors
    
class StringGrouper:
    english_letter_freq: dict[str, float] = {
        "A": 8.17,
        "B": 1.49,
        "C": 2.78,
        "D": 4.25,
        "E": 12.70,
        "F": 2.23,
        "G": 2.02,
        "H": 6.09,
        "I": 6.97,
        "J": 0.15,
        "K": 0.77,
        "L": 4.03,
        "M": 2.41,
        "N": 6.75,
        "O": 7.51,
        "P": 1.93,
        "Q": 0.10,
        "R": 5.99,
        "S": 6.33,
        "T": 9.06,
        "U": 2.76,
        "V": 0.98,
        "W": 2.36,
        "X": 0.15,
        "Y": 1.97,
        "Z": 0.07
    }
    alphabet = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ'

    @staticmethod
    def group_by_length(s: str, length: int) -> list[str]:
        return [s[i:i+length] for i in range(0, len(s), length) if i + length <= len(s)]

    @staticmethod
    def get_indexed_strings(l: list[str]) -> dict[int, str]:
        key_length = len(l[0])
        indexed_strings = {}

        for i in range(key_length):
            indexed_strings[i] = ''.join(s[i] for s in l if i < len(s))
        return indexed_strings

    @staticmethod
    def group_and_index(s: str, length: int) -> dict[int, str]:
        grouped = StringGrouper.group_by_length(s, length)
        indexed = StringGrouper.get_indexed_strings(grouped)
        return indexed
    
    @staticmethod
    def calculate_letter_frequency(s: str) -> dict[str, float]:
        frequency = defaultdict(int)
        for char in s:
            frequency[char] += 1
        total_chars = len(s)
        frequency_percentage = {char: round((count / total_chars) * 100, 2) for char, count in frequency.items()}
        return dict(sorted(frequency_percentage.items(), key=lambda item: item[0]))
    
    @staticmethod
    def get_best_caesar_shift(calc_freq: dict[str, float]) -> tuple[int, dict[str, float]]:
        alphabet = StringGrouper.alphabet
        calc_freq_list = [calc_freq.get(letter, 0.0) for letter in alphabet]
        ref_freq_list = [StringGrouper.english_letter_freq.get(letter, 0.0) for letter in alphabet]

        best_shift = 0
        min_diff = float('inf')
        best_shift_freq_dict = {}
        for shift in range(26):
            shifted = calc_freq_list[shift:] + calc_freq_list[:shift]
            distance = sum((a - b) ** 2 for a, b in zip(shifted, ref_freq_list))
            if distance < min_diff:
                min_diff = distance
                best_shift = shift
                best_shift_freq_dict = {letter: freq for letter, freq in zip(alphabet, shifted)}
        return best_shift, best_shift_freq_dict


class Solver:
    def __init__(self):
        self.ngram_frequencies: dict[str, NGram] = {}

    def load_ciphertext(self, filepath):
        with open(filepath, 'r') as file:
            self.ciphertext = file.read().strip()
        self.ciphertext = ''.join(filter(str.isalpha, self.ciphertext)).upper()

    def count_ngram_frequencies(self, n=3):
        for i in range(len(self.ciphertext) - n + 1):
            ngram = self.ciphertext[i:i+n]
            if ngram in self.ngram_frequencies:
                self.ngram_frequencies[ngram].newNGramSeen(i)
            else:
                self.ngram_frequencies[ngram] = NGram(ngram, i)

    def get_ngram_frequencies(self):
        ngram_freqs = {ngram: ngram_obj.distances for ngram, ngram_obj in self.ngram_frequencies.items()}
        sorted_ngrams = dict(sorted(ngram_freqs.items(), key=lambda item: len(item[1]), reverse=True))
        return sorted_ngrams
    
    def get_ranked_factors(self):
        all_distances = []
        for ngram_obj in self.ngram_frequencies.values():
            all_distances.extend(ngram_obj.distances)
        ranked_factors = Factorizer.rank_common_factors(all_distances)
        return ranked_factors
    
    def solve_key(self, key_length: int) -> str:
        grouped_indexed = StringGrouper.group_and_index(self.ciphertext, key_length)
        key = ''
        for index in range(key_length):
            group_string = grouped_indexed.get(index, '')
            if group_string:
                freq = StringGrouper.calculate_letter_frequency(group_string)
                best_shift, _ = StringGrouper.get_best_caesar_shift(freq)
                key += StringGrouper.alphabet[best_shift]
            else:
                key += '?'
        return key
    
    def solve(self, key: str) -> str:
        decrypted = []
        key_length = len(key)
        for i, char in enumerate(self.ciphertext):
            if char in StringGrouper.alphabet:
                key_char = key[i % key_length]
                shift = StringGrouper.alphabet.index(key_char)
                decrypted_char = StringGrouper.alphabet[(StringGrouper.alphabet.index(char) - shift) % 26]
                decrypted.append(decrypted_char)
            else:
                decrypted.append(char)
        return ''.join(decrypted)


solver = Solver()
filename = 'cipher.txt'
ngram_length = 3
solver.load_ciphertext(filename)
# print(solver.ciphertext)
solver.count_ngram_frequencies(n=ngram_length)

# tampilkan keseringan n-gram dan distancenya cik
ngram_frequencies = solver.get_ngram_frequencies()
print("Format\nNo. [N-gram] — [Distances]\n")
for idx, (ngram, distances) in enumerate(ngram_frequencies.items(), 1):
    if len(distances) >= 1:
        print(f"{idx:03d}. [{ngram}] — {distances}")

# tunjukkan faktor-faktor yang paling sering muncul dr semua distance la
ranked_factors = solver.get_ranked_factors()
print("\nTen most common factors:")
i = 0
for factor, count in ranked_factors.items():
    if factor == 1:
        continue
    if i < 10:
        print(f"{factor}: {count}")
        i += 1

# print()
# grouped_indexed = StringGrouper.group_and_index(solver.ciphertext, 6)
# # for index, string in grouped_indexed.items():
# #     print(f"Index {index}: {string}")
# test_freq = StringGrouper.calculate_letter_frequency(grouped_indexed[2])
# best_shift, best_shift_freq_dict = StringGrouper.get_best_caesar_shift(test_freq)
# print("Best Caesar shift for index 2:", best_shift)
# print("Shifted frequency dict:", best_shift_freq_dict)

# solp
print()
key_length = input("Enter suspected key length: ")
key_length = int(key_length)
key = solver.solve_key(key_length)
print("Deduced key:", key)
decrypted_text = solver.solve(key)
with open(f'decrypted_{filename}', 'w') as f:
    f.write(decrypted_text)
print(f"Decrypted text written to decrypted_{filename}")