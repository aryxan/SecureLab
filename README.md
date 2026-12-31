# SecureLab

A collection of cybersecurity tools for learning and practical security research.

## Python Classical Encryption Assignment

Repository: https://github.com/aryxan/SecureLab

This project demonstrates three classical encryption algorithms in Python for the ELC Secure Network Configuration assignment.

### Algorithms

- **Caesar Cipher:** A substitution cipher that shifts every alphabetic character by a fixed number of positions.
- **Playfair Cipher:** A digraph cipher that encrypts pairs of letters using a 5x5 keyword-based matrix. The letters I and J share one cell.
- **Hill Cipher:** A polygraphic cipher that converts letters to numbers and multiplies blocks of letters by an invertible matrix modulo 26.

These algorithms are useful for learning cryptography foundations, but they are not suitable for protecting real financial data. Modern applications should use well-tested algorithms such as AES through a trusted cryptographic library.

### Features

- Commented Caesar, Playfair, and Hill cipher implementations
- Encryption and decryption functions
- Key saving and loading through `keys.json`
- Plaintext and ciphertext text-file processing
- Encryption and decryption timing measurements
- JSON timing results
- A comparison graph
- Terminal clearing at program startup

### Requirements

- Python 3.10 or newer
- `matplotlib`

Install the dependency:

```bash
python -m pip install -r requirements.txt
```

### How to run

Place `Text_To_Be_Encypted.txt` in the same folder as `secure_network_assignment.py`, then run:

```bash
python secure_network_assignment.py
```

The program creates:

- `keys.json`
- `caesar_ciphertext.txt`
- `playfair_ciphertext.txt`
- `hill_ciphertext.txt`
- `timing_results.json`
- `timing_graph.png`

The selected sample keys are stored in `keys.json`. They can be changed in the `main()` function if different keys are required.

### Assignment notes

Timing results depend on the computer, Python version, input length, and timing repetitions. Use the generated graph and results in the Word report. Explain that practical encryption design balances security, speed, implementation quality, and key management.

### Project branch

https://github.com/aryxan/SecureLab/tree/python-classical-encryption

## SecureLab

This repository also contains other educational cybersecurity tools. Use all tools only on systems where you have permission.

## Author

Aryan Gupta
