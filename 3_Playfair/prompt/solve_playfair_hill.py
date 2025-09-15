import random
import math
from collections import defaultdict

class PlayfairSolver:
    def __init__(self):
        self.alphabet = 'ABCDEFGHIKLMNOPQRSTUVWXYZ'  # J is removed in Playfair
        self.english_bigram_freq = {
            'TH': 3.56, 'HE': 3.07, 'IN': 2.43, 'ER': 2.05, 'AN': 1.99,
            'RE': 1.85, 'ON': 1.76, 'AT': 1.49, 'EN': 1.45, 'ND': 1.35,
            'TI': 1.34, 'ES': 1.34, 'OR': 1.28, 'OF': 1.20, 'ED': 1.17,
            'IS': 1.13, 'AR': 1.02, 'TE': 1.00, 'IT': 0.99, 'TO': 0.96,
            'ST': 0.92, 'NT': 0.92, 'OU': 0.87, 'AS': 0.87, 'HA': 0.83,
            'ET': 0.76, 'NG': 0.76, 'AL': 0.74, 'SE': 0.73, 'ME': 0.72
        }
        
    def load_ciphertext(self, filepath):
        """Load and preprocess ciphertext"""
        with open(filepath, 'r') as file:
            text = file.read().strip()
        # Remove non-alphabetic characters and convert to uppercase
        self.ciphertext = ''.join(filter(str.isalpha, text)).upper()
        # Replace J with I (Playfair convention)
        self.ciphertext = self.ciphertext.replace('J', 'I')
        
    def create_initial_key(self):
        """Create a random initial 5x5 Playfair key matrix"""
        shuffled = list(self.alphabet)
        random.shuffle(shuffled)
        key_matrix = []
        for i in range(5):
            key_matrix.append(shuffled[i*5:(i+1)*5])
        return key_matrix
    
    def get_position(self, char, key_matrix):
        """Get row, col position of character in key matrix"""
        for i, row in enumerate(key_matrix):
            for j, c in enumerate(row):
                if c == char:
                    return i, j
        return None, None
    
    def decrypt_bigram(self, bigram, key_matrix):
        """Decrypt a single bigram using Playfair rules"""
        char1, char2 = bigram[0], bigram[1]
        row1, col1 = self.get_position(char1, key_matrix)
        row2, col2 = self.get_position(char2, key_matrix)
        
        if row1 is None or row2 is None:
            return bigram  # Return unchanged if character not in matrix
        
        if row1 == row2:  # Same row
            # Move left
            new_col1 = (col1 - 1) % 5
            new_col2 = (col2 - 1) % 5
            return key_matrix[row1][new_col1] + key_matrix[row2][new_col2]
        elif col1 == col2:  # Same column
            # Move up
            new_row1 = (row1 - 1) % 5
            new_row2 = (row2 - 1) % 5
            return key_matrix[new_row1][col1] + key_matrix[new_row2][col2]
        else:  # Rectangle
            return key_matrix[row1][col2] + key_matrix[row2][col1]
    
    def decrypt_text(self, key_matrix):
        """Decrypt the entire ciphertext using the key matrix"""
        decrypted = ""
        # Process text in bigrams
        for i in range(0, len(self.ciphertext), 2):
            if i + 1 < len(self.ciphertext):
                bigram = self.ciphertext[i:i+2]
                decrypted += self.decrypt_bigram(bigram, key_matrix)
            else:
                decrypted += self.ciphertext[i]  # Handle odd length
        return decrypted
    
    def calculate_bigram_frequencies(self, text):
        """Calculate bigram frequencies in the text"""
        bigram_count = defaultdict(int)
        total_bigrams = 0
        
        for i in range(len(text) - 1):
            bigram = text[i:i+2]
            if bigram.isalpha():
                bigram_count[bigram] += 1
                total_bigrams += 1
        
        # Convert to percentages
        bigram_freq = {}
        for bigram, count in bigram_count.items():
            bigram_freq[bigram] = (count / total_bigrams) * 100
        
        return bigram_freq
    
    def calculate_fitness(self, text):
        """Calculate fitness score based on English bigram frequencies"""
        text_bigrams = self.calculate_bigram_frequencies(text)
        score = 0.0
        
        # Calculate chi-squared-like fitness
        for bigram, expected_freq in self.english_bigram_freq.items():
            observed_freq = text_bigrams.get(bigram, 0.0)
            # Use sum of squared differences (lower is better)
            score += (observed_freq - expected_freq) ** 2
        
        return score
    
    def swap_random_positions(self, key_matrix):
        """Randomly swap two positions in the key matrix"""
        new_matrix = [row[:] for row in key_matrix]  # Deep copy
        
        # Choose two random positions
        pos1 = (random.randint(0, 4), random.randint(0, 4))
        pos2 = (random.randint(0, 4), random.randint(0, 4))
        
        # Ensure different positions
        while pos1 == pos2:
            pos2 = (random.randint(0, 4), random.randint(0, 4))
        
        # Swap characters
        char1 = new_matrix[pos1[0]][pos1[1]]
        char2 = new_matrix[pos2[0]][pos2[1]]
        new_matrix[pos1[0]][pos1[1]] = char2
        new_matrix[pos2[0]][pos2[1]] = char1
        
        return new_matrix
    
    def swap_random_rows(self, key_matrix):
        """Swap two random rows in the key matrix"""
        new_matrix = [row[:] for row in key_matrix]  # Deep copy
        row1 = random.randint(0, 4)
        row2 = random.randint(0, 4)
        while row1 == row2:
            row2 = random.randint(0, 4)
        
        new_matrix[row1], new_matrix[row2] = new_matrix[row2], new_matrix[row1]
        return new_matrix
    
    def swap_random_columns(self, key_matrix):
        """Swap two random columns in the key matrix"""
        new_matrix = [row[:] for row in key_matrix]  # Deep copy
        col1 = random.randint(0, 4)
        col2 = random.randint(0, 4)
        while col1 == col2:
            col2 = random.randint(0, 4)
        
        for i in range(5):
            new_matrix[i][col1], new_matrix[i][col2] = new_matrix[i][col2], new_matrix[i][col1]
        
        return new_matrix
    
    def reverse_random_row(self, key_matrix):
        """Reverse a random row in the key matrix"""
        new_matrix = [row[:] for row in key_matrix]  # Deep copy
        row_idx = random.randint(0, 4)
        new_matrix[row_idx] = new_matrix[row_idx][::-1]
        return new_matrix
    
    def reverse_random_column(self, key_matrix):
        """Reverse a random column in the key matrix"""
        new_matrix = [row[:] for row in key_matrix]  # Deep copy
        col_idx = random.randint(0, 4)
        
        # Extract column, reverse it, and put it back
        column = [new_matrix[i][col_idx] for i in range(5)]
        column.reverse()
        for i in range(5):
            new_matrix[i][col_idx] = column[i]
        
        return new_matrix
    
    def multiple_swaps(self, key_matrix, num_swaps=None):
        """Perform multiple random swaps in one operation"""
        if num_swaps is None:
            num_swaps = random.randint(2, 5)
        
        new_matrix = [row[:] for row in key_matrix]  # Deep copy
        
        for _ in range(num_swaps):
            pos1 = (random.randint(0, 4), random.randint(0, 4))
            pos2 = (random.randint(0, 4), random.randint(0, 4))
            
            while pos1 == pos2:
                pos2 = (random.randint(0, 4), random.randint(0, 4))
            
            char1 = new_matrix[pos1[0]][pos1[1]]
            char2 = new_matrix[pos2[0]][pos2[1]]
            new_matrix[pos1[0]][pos1[1]] = char2
            new_matrix[pos2[0]][pos2[1]] = char1
        
        return new_matrix
    
    def random_permutation(self, key_matrix):
        """Apply random permutation strategies"""
        strategies = [
            self.swap_random_positions,
            self.swap_random_rows,
            self.swap_random_columns,
            self.reverse_random_row,
            self.reverse_random_column,
            self.multiple_swaps
        ]
        
        # Choose strategy based on temperature or randomly
        strategy = random.choice(strategies)
        return strategy(key_matrix)
    
    def solve(self, max_iterations=50000, initial_temp=100.0, cooling_rate=0.9995):
        """Solve using simulated annealing with enhanced randomization"""
        # Initialize
        current_key = self.create_initial_key()
        current_decryption = self.decrypt_text(current_key)
        current_fitness = self.calculate_fitness(current_decryption)
        
        best_key = [row[:] for row in current_key]
        best_decryption = current_decryption
        best_fitness = current_fitness
        
        temperature = initial_temp
        stagnation_counter = 0
        last_improvement = 0
        
        print(f"Starting simulated annealing...")
        print(f"Initial fitness: {current_fitness:.2f}")
        
        for iteration in range(max_iterations):
            # Adaptive perturbation based on temperature and stagnation
            if temperature > initial_temp * 0.5:
                # High temperature: more aggressive moves
                if random.random() < 0.3:
                    new_key = self.multiple_swaps(current_key, random.randint(3, 6))
                else:
                    new_key = self.random_permutation(current_key)
            elif stagnation_counter > 1000:
                # Stuck in local minimum: very aggressive moves
                if random.random() < 0.4:
                    new_key = self.multiple_swaps(current_key, random.randint(4, 8))
                elif random.random() < 0.7:
                    # Combination of moves
                    new_key = self.random_permutation(current_key)
                    new_key = self.random_permutation(new_key)
                else:
                    new_key = self.random_permutation(current_key)
                stagnation_counter = 0
            else:
                # Normal operation: mix of conservative and aggressive moves
                if random.random() < 0.6:
                    new_key = self.random_permutation(current_key)
                else:
                    new_key = self.multiple_swaps(current_key, random.randint(2, 4))
            
            new_decryption = self.decrypt_text(new_key)
            new_fitness = self.calculate_fitness(new_decryption)
            
            # Calculate acceptance probability
            delta = new_fitness - current_fitness
            accept = False
            
            if delta < 0:  # Better solution (lower fitness is better)
                accept = True
                stagnation_counter = 0
                last_improvement = iteration
            else:
                # Accept worse solution with probability
                probability = math.exp(-delta / temperature) if temperature > 0 else 0
                if random.random() < probability:
                    accept = True
                stagnation_counter += 1
            
            if accept:
                current_key = new_key
                current_decryption = new_decryption
                current_fitness = new_fitness
                
                # Update best solution if necessary
                if new_fitness < best_fitness:
                    best_key = [row[:] for row in new_key]
                    best_decryption = new_decryption
                    best_fitness = new_fitness
                    print(f"New best fitness at iteration {iteration}: {best_fitness:.2f}")
            
            # Adaptive cooling based on progress
            if iteration - last_improvement > 5000:
                # Slow progress: cool faster
                temperature *= (cooling_rate * 0.999)
            else:
                temperature *= cooling_rate
            
            # Restart mechanism if stuck for too long
            if stagnation_counter > 5000:
                print(f"Restarting from random key at iteration {iteration}")
                current_key = self.create_initial_key()
                current_decryption = self.decrypt_text(current_key)
                current_fitness = self.calculate_fitness(current_decryption)
                temperature = initial_temp * 0.5  # Restart with lower temperature
                stagnation_counter = 0
            
            # Progress report
            if iteration % 5000 == 0:
                print(f"Iteration {iteration}: Current fitness = {current_fitness:.2f}, Best = {best_fitness:.2f}, Temp = {temperature:.4f}, Stagnation = {stagnation_counter}")
        
        self.best_key = best_key
        self.best_decryption = best_decryption
        self.best_fitness = best_fitness
        
        return best_key, best_decryption, best_fitness
    
    def print_key_matrix(self, key_matrix):
        """Print the key matrix in a readable format"""
        print("Key Matrix:")
        for row in key_matrix:
            print(' '.join(row))
    
    def write_results(self, output_file):
        """Write results to file"""
        with open(output_file, 'w') as f:
            f.write("Playfair Cipher Cracking Results\n")
            f.write("=" * 40 + "\n\n")
            
            f.write("Best Key Matrix:\n")
            for row in self.best_key:
                f.write(' '.join(row) + "\n")
            
            f.write(f"\nBest Fitness Score: {self.best_fitness:.2f}\n\n")
            f.write("Decrypted Text:\n")
            f.write(self.best_decryption + "\n")

# Example usage
if __name__ == "__main__":
    solver = PlayfairSolver()
    
    # Load ciphertext
    cipher_file = "cipher.txt"
    solver.load_ciphertext(cipher_file)
    
    print(f"Loaded ciphertext: {solver.ciphertext[:100]}...")
    print(f"Ciphertext length: {len(solver.ciphertext)}")
    
    # Solve using simulated annealing
    best_key, best_decryption, best_fitness = solver.solve()
    
    print("\n" + "="*50)
    print("RESULTS:")
    print("="*50)
    solver.print_key_matrix(best_key)
    print(f"\nBest fitness: {best_fitness:.2f}")
    print(f"\nDecrypted text preview: {best_decryption[:200]}...")
    
    # Write results to file
    solver.write_results("playfair_results.txt")
    print("\nResults written to playfair_results.txt")
