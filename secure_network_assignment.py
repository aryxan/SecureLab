"""Secure Network Configuration assignment.

This program demonstrates three classical ciphers:
    1. Caesar Cipher
    2. Playfair Cipher
    3. Hill Cipher

It reads plaintext from a text file, saves and loads keys, creates ciphertext
files, decrypts the ciphertext, measures execution time, and creates a graph.

These ciphers are for educational purposes only. They are not suitable for
protecting real financial data.
"""

from pathlib import Path
import json
import os
import timeit

import matplotlib.pyplot as plt


# ----------------------------- File locations -----------------------------

BASE_DIR = Path(__file__).parent
# Put the provided input file beside this script. The Downloads fallback lets
# the program run immediately with the supplied assignment file.
INPUT_FILE = BASE_DIR / "Text_To_Be_Encypted.txt"
if not INPUT_FILE.exists():
    INPUT_FILE = Path("/home/mrrobot/Downloads/Text_To_Be_Encypted.txt")
KEY_FILE = BASE_DIR / "keys.json"


# ----------------------------- Caesar Cipher -------------------------------

def caesar_encrypt(text: str, shift: int) -> str:
    """Encrypt text by shifting each alphabetic character to the right."""
    result = []

    for character in text:
        if character.isalpha() and character.isascii():
            # Keep uppercase and lowercase characters in their own alphabet.
            first_letter = ord("A") if character.isupper() else ord("a")
            encrypted = chr((ord(character) - first_letter + shift) % 26 + first_letter)
            result.append(encrypted)
        else:
            # Spaces, numbers, punctuation, and newlines are unchanged.
            result.append(character)

    return "".join(result)


def caesar_decrypt(text: str, shift: int) -> str:
    """Decrypt Caesar ciphertext by shifting characters back."""
    return caesar_encrypt(text, -shift)


# ----------------------------- Playfair Cipher ------------------------------

def create_playfair_square(keyword: str) -> list[list[str]]:
    """Create a 5x5 Playfair square using I/J as one combined character."""
    alphabet = "ABCDEFGHIKLMNOPQRSTUVWXYZ"  # J is omitted and represented by I.
    characters = []

    # Add the keyword first, removing duplicate letters.
    for character in (keyword.upper() + alphabet):
        if character == "J":
            character = "I"
        if character in alphabet and character not in characters:
            characters.append(character)

    return [characters[index:index + 5] for index in range(0, 25, 5)]


def playfair_positions(square: list[list[str]]) -> dict[str, tuple[int, int]]:
    """Map each square letter to its row and column."""
    return {
        square[row][column]: (row, column)
        for row in range(5)
        for column in range(5)
    }


def prepare_playfair_text(text: str) -> str:
    """Keep letters, convert J to I, and split repeated-letter pairs."""
    cleaned = "".join(character for character in text.upper() if character.isalpha())
    cleaned = cleaned.replace("J", "I")
    prepared = []
    index = 0

    while index < len(cleaned):
        first = cleaned[index]
        second = cleaned[index + 1] if index + 1 < len(cleaned) else "X"

        if first == second:
            prepared.extend([first, "X"])
            index += 1
        else:
            prepared.extend([first, second])
            index += 2

    return "".join(prepared)


def playfair_transform(text: str, keyword: str, encrypting: bool) -> str:
    """Encrypt or decrypt Playfair text according to the standard rules."""
    square = create_playfair_square(keyword)
    positions = playfair_positions(square)
    pairs = text if not encrypting else prepare_playfair_text(text)
    output = []
    direction = 1 if encrypting else -1

    for index in range(0, len(pairs), 2):
        first, second = pairs[index:index + 2]
        row1, column1 = positions[first]
        row2, column2 = positions[second]

        if row1 == row2:
            output.append(square[row1][(column1 + direction) % 5])
            output.append(square[row2][(column2 + direction) % 5])
        elif column1 == column2:
            output.append(square[(row1 + direction) % 5][column1])
            output.append(square[(row2 + direction) % 5][column2])
        else:
            # Rectangle rule: swap the columns of the two letters.
            output.append(square[row1][column2])
            output.append(square[row2][column1])

    return "".join(output)


def playfair_encrypt(text: str, keyword: str) -> str:
    """Encrypt plaintext with the Playfair cipher."""
    return playfair_transform(text, keyword, True)


def playfair_decrypt(text: str, keyword: str) -> str:
    """Decrypt Playfair ciphertext with the Playfair cipher."""
    return playfair_transform(text, keyword, False)


# ------------------------------- Hill Cipher --------------------------------

def determinant_3x3(matrix: list[list[int]]) -> int:
    """Calculate the determinant of a 3x3 matrix."""
    a, b, c = matrix[0]
    d, e, f = matrix[1]
    g, h, i = matrix[2]
    return a * (e * i - f * h) - b * (d * i - f * g) + c * (d * h - e * g)


def mod_inverse(number: int, modulus: int) -> int:
    """Return the modular inverse, or raise an error if none exists."""
    for candidate in range(modulus):
        if number * candidate % modulus == 1:
            return candidate
    raise ValueError(f"{number} has no modular inverse modulo {modulus}.")


def hill_inverse(matrix: list[list[int]]) -> list[list[int]]:
    """Calculate the inverse of a 3x3 Hill key matrix modulo 26."""
    determinant = determinant_3x3(matrix)
    determinant_inverse = mod_inverse(determinant % 26, 26)
    cofactors = []

    for row in range(3):
        cofactor_row = []
        for column in range(3):
            remaining_rows = [r for r in range(3) if r != row]
            remaining_columns = [c for c in range(3) if c != column]
            minor = (
                matrix[remaining_rows[0]][remaining_columns[0]]
                * matrix[remaining_rows[1]][remaining_columns[1]]
                - matrix[remaining_rows[0]][remaining_columns[1]]
                * matrix[remaining_rows[1]][remaining_columns[0]]
            )
            cofactor_row.append(((-1) ** (row + column)) * minor)
        cofactors.append(cofactor_row)

    # The adjugate is the transpose of the cofactor matrix.
    return [
        [determinant_inverse * cofactors[column][row] % 26 for column in range(3)]
        for row in range(3)
    ]


def hill_transform(text: str, matrix: list[list[int]]) -> str:
    """Transform uppercase letters in blocks of three using a Hill matrix."""
    letters = "".join(character for character in text.upper() if character.isalpha())
    padding = (-len(letters)) % 3
    letters += "X" * padding
    output = []

    for index in range(0, len(letters), 3):
        vector = [ord(character) - ord("A") for character in letters[index:index + 3]]
        result = [sum(matrix[row][column] * vector[column] for column in range(3)) % 26
                  for row in range(3)]
        output.extend(chr(value + ord("A")) for value in result)

    return "".join(output)


def hill_encrypt(text: str, matrix: list[list[int]]) -> str:
    """Encrypt plaintext using the Hill cipher."""
    return hill_transform(text, matrix)


def hill_decrypt(text: str, matrix: list[list[int]]) -> str:
    """Decrypt ciphertext using the inverse Hill key matrix."""
    return hill_transform(text, hill_inverse(matrix))


# ----------------------------- Key/file helpers -----------------------------

def save_keys(keys: dict) -> None:
    """Save all selected keys in a readable JSON text file."""
    KEY_FILE.write_text(json.dumps(keys, indent=4), encoding="utf-8")


def load_keys() -> dict:
    """Load keys from the JSON text file."""
    return json.loads(KEY_FILE.read_text(encoding="utf-8"))


def write_text(path: Path, text: str) -> None:
    """Write text to a UTF-8 text file."""
    path.write_text(text, encoding="utf-8")


# -------------------------------- Main program -------------------------------

def main() -> None:
    """Run the complete demonstration required by the assignment."""
    # Clear the terminal so each run starts with a clean display.
    os.system("cls" if os.name == "nt" else "clear")

    print("Secure Network Configuration - Classical Encryption Tool")
    print("Created for the Python Classical Encryption assignment.")
    print("Repository: https://github.com/aryxan/SecureLab")
    print("Branch: https://github.com/aryxan/SecureLab/tree/python-classical-encryption")
    print()

    plaintext = INPUT_FILE.read_text(encoding="utf-8")

    # Ask the user for keys at runtime. Press Enter to use the sample defaults.
    shift_input = input("Enter Caesar shift [3]: ").strip()
    keyword_input = input("Enter Playfair keyword [MONARCHY]: ").strip()

    caesar_shift = int(shift_input) if shift_input else 3
    playfair_keyword = keyword_input.upper() if keyword_input else "MONARCHY"

    # The Hill matrix is a valid sample key. It can be changed in this section.
    keys = {
        "caesar_shift": caesar_shift,
        "playfair_keyword": playfair_keyword,
        "hill_matrix": [[6, 24, 1], [13, 16, 10], [20, 17, 15]],
    }
    save_keys(keys)
    keys = load_keys()

    # Define encryption/decryption functions using the loaded keys.
    algorithms = {
        "Caesar": (
            lambda: caesar_encrypt(plaintext, keys["caesar_shift"]),
            lambda ciphertext: caesar_decrypt(ciphertext, keys["caesar_shift"]),
        ),
        "Playfair": (
            lambda: playfair_encrypt(plaintext, keys["playfair_keyword"]),
            lambda ciphertext: playfair_decrypt(ciphertext, keys["playfair_keyword"]),
        ),
        "Hill": (
            lambda: hill_encrypt(plaintext, keys["hill_matrix"]),
            lambda ciphertext: hill_decrypt(ciphertext, keys["hill_matrix"]),
        ),
    }

    encryption_times = {}
    decryption_times = {}

    for name, (encrypt, decrypt) in algorithms.items():
        ciphertext = encrypt()
        output_name = name.lower() + "_ciphertext.txt"
        write_text(BASE_DIR / output_name, ciphertext)

        # timeit repeats the operation and uses the average time for comparison.
        encryption_times[name] = timeit.timeit(encrypt, number=10) / 10
        decryption_times[name] = timeit.timeit(lambda: decrypt(ciphertext), number=10) / 10

        recovered = decrypt(ciphertext)
        print(f"{name}: ciphertext saved to {output_name}")
        print(f"{name}: decrypted output length = {len(recovered)} characters")

    # Save timing results so they can also be opened in Excel.
    timing_data = {"encryption_seconds": encryption_times,
                   "decryption_seconds": decryption_times}
    write_text(BASE_DIR / "timing_results.json", json.dumps(timing_data, indent=4))

    # Create a bar graph comparing encryption and decryption speed.
    names = list(algorithms)
    positions = range(len(names))
    width = 0.35
    plt.bar([position - width / 2 for position in positions],
            [encryption_times[name] for name in names], width, label="Encryption")
    plt.bar([position + width / 2 for position in positions],
            [decryption_times[name] for name in names], width, label="Decryption")
    plt.xticks(list(positions), names)
    plt.ylabel("Average time (seconds)")
    plt.title("Encryption and Decryption Time Comparison")
    plt.legend()
    plt.tight_layout()
    plt.savefig(BASE_DIR / "timing_graph.png", dpi=200)
    plt.close()

    fastest_encryption = min(encryption_times, key=encryption_times.get)
    fastest_decryption = min(decryption_times, key=decryption_times.get)
    print(f"Fastest encryption: {fastest_encryption}")
    print(f"Fastest decryption: {fastest_decryption}")
    print("Keys, ciphertexts, timing results, and the graph have been created.")


if __name__ == "__main__":
    main()
