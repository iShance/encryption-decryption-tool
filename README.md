# Encryption & Decryption Tool

A Python desktop application (Information Security course project) that encrypts
and decrypts text using two classical ciphers: the **Caesar cipher** and the
**Vigenère cipher**.

The project uses the Python standard library only: Tkinter for the GUI and
unittest for the tests. Nothing needs to be installed with pip.

![Screenshot of the application](docs/screenshot.png)

## Project structure

| File | Purpose |
|------|---------|
| `ciphers.py` | Cipher logic, input validation and the step-by-step breakdowns. No GUI code. |
| `app.py` | Tkinter GUI: the main window (`EncryptionApp`) and the Show Steps panel (`StepsPanel`). Reads the inputs, calls `ciphers.py`, shows the results or error popups. |
| `test_ciphers.py` | Unit tests for both ciphers and the step breakdowns (23 tests). |
| `README.md` | This file. |

Keeping the logic (`ciphers.py`) separate from the interface (`app.py`) means the
logic can be tested without opening a window, and the GUI never does any
encryption maths itself.

## How to run

Requires Python 3 (Tkinter is included with the standard Windows/macOS installers).

```
python app.py
```

### Using the app

1. Choose the **algorithm** (Caesar or Vigenère). The hint next to the key box changes to show what key is expected.
2. Type the message in **Plaintext**.
3. Enter the **Key** (Caesar: a number 1–25, Vigenère: letters only).
4. Click **Encrypt**. The result appears in **Ciphertext**.
5. Click **Decrypt**. The ciphertext is decrypted back into **Decrypted Text**.
6. Click **Clear All** to empty every field.
7. Optional: click **Show Steps ▶** to open the step-by-step panel (see below).

If the text or key is invalid, a popup explains the problem and the app keeps running.

### Show Steps panel

**Show Steps ▶** opens a "How it works" panel beside the main window. It explains,
one character at a time, how the current plaintext is encrypted and then decrypted
again. For example, `H ( 7 + 3) mod 26 = 10 → K` means H is letter number 7,
the key adds 3, and position 10 is K.

- **Caesar:** the panel also shows the whole alphabet and where each letter moves to.
- **Vigenère:** the panel lines up the key letters under the message, so you can
  see the key repeating and skipping spaces and punctuation.
- **Live:** it updates as you type, change the key or switch algorithm. Invalid
  input is explained inside the panel instead of a popup.
- **Closing:** click **Hide Steps ◀** or the panel's X button.

The panel only displays data. The numbers come from `caesar_steps()` and
`vigenere_steps()` in `ciphers.py`, and a unit test checks that these always
give exactly the same result as the real encrypt and decrypt functions.

![Screenshot of the Show Steps panel](docs/steps-panel.png)

## How to run the tests

From the project folder:

```
python -m unittest test_ciphers.py -v
```

Expected result: `Ran 23 tests ... OK`.

## How the ciphers work

### Caesar cipher

Every letter is shifted forward in the alphabet by the same number, the **key**.
With key 3: `A → D`, `B → E`, …, `X → A`, `Y → B`, `Z → C` (it wraps around).

- In code, each letter becomes a number (`A = 0 … Z = 25`). The cipher computes
  `(number + key) % 26` and turns the result back into a letter. The `% 26` gives the wrap-around.
- **Decryption** shifts back by the key: `(number − key) % 26`.
- Uppercase stays uppercase and lowercase stays lowercase. Spaces, digits and punctuation are copied unchanged.
- Example: `HELLO` with key `3` → `KHOOR`.

**Key validation:** leading and trailing spaces are removed first. The key must
then be a whole number from 1 to 25. Keys 0 and 26 are rejected because they
would leave the text unchanged. Text such as `abc` and decimals such as `3.5`
are also rejected.

### Vigenère cipher

The Vigenère cipher is like several Caesar ciphers used in turn. Each letter of
the key gives a different shift (`A = 0, B = 1, … , Z = 25`), and the key repeats
along the message.

Example with key `LEMON` (shifts L=11, E=4, M=12, O=14, N=13):

```
Plaintext : A T T A C K A T D A W N
Key       : L E M O N L E M O N L E
Ciphertext: L X F O P V E F R N H R
```

- **Decryption** subtracts each key letter's shift instead of adding it.
- Case is kept. Non-letters (spaces, digits, punctuation) are copied unchanged
  and **do not move the key forward**. For example, `ATTACK AT DAWN` →
  `LXFOPV EF RNHR`: the letters encrypt exactly as they do without the spaces.
- Because the same letter can encrypt to different letters, the Vigenère cipher
  resists simple frequency analysis better than Caesar.

**Key validation:** leading and trailing spaces are removed first. The key must
then contain at least one letter, and only letters A–Z (upper or lower case;
`lemon` works the same as `LEMON`). Digits, spaces inside the key, and symbols
are rejected.

### Error messages

All validation happens in `ciphers.py`, which raises a `ValueError` with one of these messages:

| Situation | Message |
|-----------|---------|
| Text is empty (or contains only spaces/newlines) | Please enter text to encrypt/decrypt. |
| Key is empty | Please enter a key. |
| Caesar key invalid | Caesar key must be a whole number between 1 and 25. |
| Vigenère key invalid | Vigenère key must contain letters only (A–Z). |

The GUI catches the `ValueError` and shows its message in a popup.

Text that contains only spaces or newlines also counts as empty, because there
is nothing to encrypt. The text itself is never trimmed, so spaces inside a
real message are kept in the output.

## Test cases

The expected outputs below were produced by running the code. They are all
covered by `test_ciphers.py`, and every test passes.

### Caesar cipher

| Test # | Description | Input | Key | Expected Output | Result (Pass/Fail) |
|---|---|---|---|---|---|
| 1 | Encrypt normal text | `HELLO` | `3` | `KHOOR` | Pass |
| 2 | Decrypt recovers original | `KHOOR` | `3` | `HELLO` | Pass |
| 3 | Different key gives different ciphertext | `HELLO` | `1` | `IFMMP` (not `KHOOR`) | Pass |
| 4 | Mixed case, digits & punctuation preserved | `Hello, World! 123` | `3` | `Khoor, Zruog! 123` | Pass |
| 5 | Wrap-around (Z → A) | `xyz XYZ` | `3` | `abc ABC` | Pass |
| 6 | Spaces around key are stripped | `HELLO` | `" 3 "` | `KHOOR` | Pass |
| 7 | Empty text | *(empty)* | `3` | ValueError: "Please enter text to encrypt/decrypt." | Pass |
| 8 | Empty key | `HELLO` | *(empty)* | ValueError: "Please enter a key." | Pass |
| 9 | Key too small | `HELLO` | `0` | ValueError: "Caesar key must be a whole number between 1 and 25." | Pass |
| 10 | Key too large | `HELLO` | `26` | ValueError: "Caesar key must be a whole number between 1 and 25." | Pass |
| 11 | Key not a number | `HELLO` | `abc` | ValueError: "Caesar key must be a whole number between 1 and 25." | Pass |
| 12 | Key not a whole number | `HELLO` | `3.5` | ValueError: "Caesar key must be a whole number between 1 and 25." | Pass |

### Vigenère cipher

| Test # | Description | Input | Key | Expected Output | Result (Pass/Fail) |
|---|---|---|---|---|---|
| 1 | Encrypt normal text | `ATTACKATDAWN` | `LEMON` | `LXFOPVEFRNHR` | Pass |
| 2 | Decrypt recovers original | `LXFOPVEFRNHR` | `LEMON` | `ATTACKATDAWN` | Pass |
| 3 | Different key gives different ciphertext | `ATTACKATDAWN` | `KEY` | `KXRKGIKXBKAL` (not `LXFOPVEFRNHR`) | Pass |
| 4 | Mixed case & punctuation preserved | `Attack at Dawn!` | `LEMON` | `Lxfopv ef Rnhr!` | Pass |
| 5 | Spaces do not advance the key | `ATTACK AT DAWN` | `LEMON` | `LXFOPV EF RNHR` | Pass |
| 6 | Key is case-insensitive | `ATTACKATDAWN` | `lemon` | `LXFOPVEFRNHR` | Pass |
| 7 | Empty text | *(empty)* | `LEMON` | ValueError: "Please enter text to encrypt/decrypt." | Pass |
| 8 | Key contains a digit | `HELLO` | `key1` | ValueError: "Vigenère key must contain letters only (A–Z)." | Pass |
| 9 | Key contains a space | `HELLO` | `a b` | ValueError: "Vigenère key must contain letters only (A–Z)." | Pass |
| 10 | Empty key | `HELLO` | *(empty)* | ValueError: "Please enter a key." | Pass |

## Limitations

These are classical ciphers, studied to understand the basic ideas of
encryption. They are **not secure** for real data:

- **Caesar** has only 25 possible keys, so an attacker can try them all (brute force) in moments.
- **Vigenère** can be broken by finding the key length (Kasiski examination or
  the index of coincidence) and then running frequency analysis on each key position.
