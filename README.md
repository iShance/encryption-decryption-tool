# Encryption & Decryption Tool

Information Security course project. A desktop app in Python that encrypts and
decrypts text with the Caesar cipher and the Vigenère cipher.

Only the standard library is used (Tkinter for the GUI, unittest for the tests),
so there is nothing to install.

![App](docs/screenshot.png)

## Files

- `ciphers.py` - the two ciphers and the input validation
- `app.py` - the Tkinter GUI
- `test_ciphers.py` - unit tests

## Running the app

```
python app.py
```

Pick Caesar or Vigenère, type the plaintext and the key, then press Encrypt.
Decrypt turns the ciphertext back into the original text, and Clear empties
all the fields. If the text or key is not valid, an error message pops up.

The Show Steps button opens a second window next to the app that goes through
the encryption and decryption letter by letter, for example
`H ( 7 + 3) mod 26 = 10 → K`. It updates while you type.

On a tablet or phone (for example with Pydroid 3 on Android) the app fills the
whole screen, so there is no room for a second window. There the steps are
shown inside the main window instead: on the right in landscape, and below the
buttons in portrait.

![Steps window](docs/steps-panel.png)

## Running the tests

```
python -m unittest test_ciphers.py -v
```

There are 23 tests and they all pass.

## How the ciphers work

### Caesar

Each letter is moved forward in the alphabet by the key. With key 3, A becomes D,
B becomes E, and at the end X becomes A, Y becomes B and Z becomes C.

In the code every letter is turned into a number (A = 0 ... Z = 25), then
`(number + key) % 26` gives the new letter. The `% 26` is what wraps Z back to A.
Decryption does `(number - key) % 26`. Upper and lower case are kept, and spaces,
digits and punctuation are not changed.

Key: spaces around it are removed first, then it has to be a whole number from
1 to 25. 0 and 26 are not allowed because they would not change the text.
Something like `abc` or `3.5` is rejected.

### Vigenère

Like Caesar, but each letter of the key gives its own shift (A = 0, B = 1 ... Z = 25)
and the key repeats along the message:

```
Plaintext : A T T A C K A T D A W N
Key       : L E M O N L E M O N L E
Ciphertext: L X F O P V E F R N H R
```

Decryption subtracts the shifts instead of adding them. Case is kept, and
characters that are not letters are copied as they are and do not use up a
key letter, so `ATTACK AT DAWN` gives `LXFOPV EF RNHR`.

Key: spaces around it are removed first, then it can only contain the letters
A to Z (upper or lower case, so `lemon` is the same as `LEMON`). Digits, spaces
inside the key and symbols are rejected.

### Error messages

- Empty text (or only spaces): "Please enter text to encrypt/decrypt."
- Empty key: "Please enter a key."
- Wrong Caesar key: "Caesar key must be a whole number between 1 and 25."
- Wrong Vigenère key: "Vigenère key must contain letters only (A–Z)."

## Test cases

### Caesar

| Test # | Description | Input | Key | Expected Output | Result (Pass/Fail) |
|---|---|---|---|---|---|
| 1 | Encrypt normal text | `HELLO` | `3` | `KHOOR` | Pass |
| 2 | Decrypt gives back the original | `KHOOR` | `3` | `HELLO` | Pass |
| 3 | Different key, different ciphertext | `HELLO` | `1` | `IFMMP` | Pass |
| 4 | Case, digits and punctuation kept | `Hello, World! 123` | `3` | `Khoor, Zruog! 123` | Pass |
| 5 | Wrap around from Z to A | `xyz XYZ` | `3` | `abc ABC` | Pass |
| 6 | Spaces around the key | `HELLO` | `" 3 "` | `KHOOR` | Pass |
| 7 | Empty text | (empty) | `3` | ValueError: "Please enter text to encrypt/decrypt." | Pass |
| 8 | Empty key | `HELLO` | (empty) | ValueError: "Please enter a key." | Pass |
| 9 | Key too small | `HELLO` | `0` | ValueError: "Caesar key must be a whole number between 1 and 25." | Pass |
| 10 | Key too big | `HELLO` | `26` | ValueError: "Caesar key must be a whole number between 1 and 25." | Pass |
| 11 | Key is not a number | `HELLO` | `abc` | ValueError: "Caesar key must be a whole number between 1 and 25." | Pass |
| 12 | Key is not a whole number | `HELLO` | `3.5` | ValueError: "Caesar key must be a whole number between 1 and 25." | Pass |

### Vigenère

| Test # | Description | Input | Key | Expected Output | Result (Pass/Fail) |
|---|---|---|---|---|---|
| 1 | Encrypt normal text | `ATTACKATDAWN` | `LEMON` | `LXFOPVEFRNHR` | Pass |
| 2 | Decrypt gives back the original | `LXFOPVEFRNHR` | `LEMON` | `ATTACKATDAWN` | Pass |
| 3 | Different key, different ciphertext | `ATTACKATDAWN` | `KEY` | `KXRKGIKXBKAL` | Pass |
| 4 | Case and punctuation kept | `Attack at Dawn!` | `LEMON` | `Lxfopv ef Rnhr!` | Pass |
| 5 | Spaces don't move the key | `ATTACK AT DAWN` | `LEMON` | `LXFOPV EF RNHR` | Pass |
| 6 | Lowercase key | `ATTACKATDAWN` | `lemon` | `LXFOPVEFRNHR` | Pass |
| 7 | Empty text | (empty) | `LEMON` | ValueError: "Please enter text to encrypt/decrypt." | Pass |
| 8 | Key has a digit | `HELLO` | `key1` | ValueError: "Vigenère key must contain letters only (A–Z)." | Pass |
| 9 | Key has a space | `HELLO` | `a b` | ValueError: "Vigenère key must contain letters only (A–Z)." | Pass |
| 10 | Empty key | `HELLO` | (empty) | ValueError: "Please enter a key." | Pass |
