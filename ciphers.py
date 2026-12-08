"""
ciphers.py
==========
Pure cipher logic for the Encryption & Decryption Tool.

This module contains NO GUI code. It provides:
    * Input validation (raises ValueError with a clear message)
    * Caesar cipher   - encrypt / decrypt
    * Vigenère cipher - encrypt / decrypt
    * Step-by-step breakdowns of both ciphers (for the "Show Steps" panel)

Keeping the logic separate from the GUI means it can be unit-tested
on its own (see test_ciphers.py) and reused by any interface.
"""

ALPHABET_SIZE = 26  # Number of letters in the English alphabet (A-Z)

# Error messages (kept as constants so the GUI and the tests use the exact same text)
EMPTY_TEXT_MSG = "Please enter text to encrypt/decrypt."
EMPTY_KEY_MSG = "Please enter a key."
CAESAR_KEY_MSG = "Caesar key must be a whole number between 1 and 25."
VIGENERE_KEY_MSG = "Vigenère key must contain letters only (A–Z)."


# ---------------------------------------------------------------------------
# Helper functions
# ---------------------------------------------------------------------------

def _is_upper(ch):
    """Return True if ch is an English uppercase letter A-Z."""
    return "A" <= ch <= "Z"


def _is_lower(ch):
    """Return True if ch is an English lowercase letter a-z."""
    return "a" <= ch <= "z"


def _is_letter(ch):
    """Return True if ch is an English letter (A-Z or a-z)."""
    return _is_upper(ch) or _is_lower(ch)


def _shift_letter(ch, shift):
    """
    Shift a single character by `shift` positions in the alphabet.

    - Uppercase stays uppercase, lowercase stays lowercase.
    - Anything that is not an English letter (spaces, digits,
      punctuation, accented letters ...) is returned unchanged.
    - A negative shift moves backwards (used for decryption).

    Example: _shift_letter("Y", 3) -> "B"   (wraps around Z -> A)
    """
    if _is_upper(ch):
        base = ord("A")
    elif _is_lower(ch):
        base = ord("a")
    else:
        return ch  # not a letter -> leave it as it is

    # 1. Convert the letter to a number 0-25   (A=0, B=1, ..., Z=25)
    # 2. Add the shift and wrap around with % 26
    # 3. Convert the number back to a letter
    position = ord(ch) - base
    new_position = (position + shift) % ALPHABET_SIZE
    return chr(base + new_position)


def _validate_text(text):
    """
    Raise ValueError if the text is empty (or only spaces/newlines).
    Note: we only CHECK the text here - we never strip or change it,
    so spaces inside the message are preserved in the output.
    """
    if text is None or str(text).strip() == "":
        raise ValueError(EMPTY_TEXT_MSG)


def _clean_key(key):
    """
    Convert the key to a string and strip leading/trailing whitespace.
    Raise ValueError if nothing is left.
    """
    if key is None:
        raise ValueError(EMPTY_KEY_MSG)
    key = str(key).strip()
    if key == "":
        raise ValueError(EMPTY_KEY_MSG)
    return key


# ---------------------------------------------------------------------------
# Key validation (public, so the GUI could also use them directly)
# ---------------------------------------------------------------------------

def validate_caesar_key(key):
    """
    Check a Caesar key and return it as an int.

    Rules:
        * must not be empty
        * must be a whole number (no letters, no decimals like "3.5")
        * must be between 1 and 25 (0 and 26 would not change the text)
    """
    key = _clean_key(key)

    # str.isdigit() rejects "abc", "3.5", "-3", "+3" etc. in one simple check.
    # The isascii() check rejects non-English digits such as Arabic-Indic "٣".
    if not (key.isascii() and key.isdigit()):
        raise ValueError(CAESAR_KEY_MSG)

    shift = int(key)
    if shift < 1 or shift > 25:
        raise ValueError(CAESAR_KEY_MSG)
    return shift


def validate_vigenere_key(key):
    """
    Check a Vigenère key and return it in UPPERCASE.

    Rules:
        * must not be empty
        * must contain English letters A-Z only (case-insensitive):
          no digits, no spaces inside, no symbols
    """
    key = _clean_key(key)

    # Check BEFORE converting to uppercase: some non-English letters turn
    # into English ones when uppercased (e.g. "ß" -> "SS"), and those must
    # still be rejected.
    for ch in key:
        if not (_is_upper(ch) or _is_lower(ch)):
            raise ValueError(VIGENERE_KEY_MSG)
    return key.upper()


# ---------------------------------------------------------------------------
# Caesar cipher
# ---------------------------------------------------------------------------

def caesar_encrypt(text, key):
    """
    Encrypt `text` with the Caesar cipher.

    Every letter is shifted FORWARD by the same number (the key).
    Example: caesar_encrypt("HELLO", 3) -> "KHOOR"
    """
    _validate_text(text)
    shift = validate_caesar_key(key)
    return "".join(_shift_letter(ch, shift) for ch in text)


def caesar_decrypt(text, key):
    """
    Decrypt Caesar ciphertext by shifting every letter BACK by the key.
    Example: caesar_decrypt("KHOOR", 3) -> "HELLO"
    """
    _validate_text(text)
    shift = validate_caesar_key(key)
    return "".join(_shift_letter(ch, -shift) for ch in text)


# ---------------------------------------------------------------------------
# Vigenère cipher
# ---------------------------------------------------------------------------

def _vigenere(text, key, direction):
    """
    Shared Vigenère routine used by both encrypt and decrypt.

    direction = +1 -> encrypt (shift forward)
    direction = -1 -> decrypt (shift backward)

    Each letter of the key gives a shift amount: A=0, B=1, ..., Z=25.
    The key is repeated along the message. The key position only moves
    forward when a LETTER is processed, so spaces, digits and punctuation
    pass through unchanged and do not "use up" a key letter.
    """
    _validate_text(text)
    key = validate_vigenere_key(key)

    result = []
    key_index = 0  # which letter of the key we are currently using

    for ch in text:
        if _is_upper(ch) or _is_lower(ch):
            key_letter = key[key_index % len(key)]
            shift = ord(key_letter) - ord("A")       # A=0 ... Z=25
            result.append(_shift_letter(ch, direction * shift))
            key_index += 1                           # advance ONLY on letters
        else:
            result.append(ch)                        # non-letter: copy as-is

    return "".join(result)


def vigenere_encrypt(text, key):
    """
    Encrypt `text` with the Vigenère cipher.
    Example: vigenere_encrypt("ATTACKATDAWN", "LEMON") -> "LXFOPVEFRNHR"
    """
    return _vigenere(text, key, direction=1)


def vigenere_decrypt(text, key):
    """
    Decrypt Vigenère ciphertext (the reverse of vigenere_encrypt).
    Example: vigenere_decrypt("LXFOPVEFRNHR", "LEMON") -> "ATTACKATDAWN"
    """
    return _vigenere(text, key, direction=-1)


# ---------------------------------------------------------------------------
# Step-by-step breakdown (used by the "Show Steps" panel in the GUI)
# ---------------------------------------------------------------------------
#
# These functions do the same work as the encrypt/decrypt functions above,
# but instead of returning only the final text they return one "step" per
# character with every number involved. The GUI just displays these steps.
# A unit test checks that joining the step results always gives exactly the
# same output as the real encrypt/decrypt functions.

def _letter_step(ch, shift, direction, key_letter=None):
    """Describe how one letter is shifted (all the numbers the panel shows)."""
    old_position = ord(ch.upper()) - ord("A")                       # A=0 ... Z=25
    new_position = (old_position + direction * shift) % ALPHABET_SIZE
    return {
        "char": ch,
        "is_letter": True,
        "key_letter": key_letter,     # Vigenère only (None for Caesar)
        "shift": shift,
        "old_position": old_position,
        "new_position": new_position,
        "result": _shift_letter(ch, direction * shift),
    }


def _non_letter_step(ch):
    """Describe a non-letter: it is copied unchanged."""
    return {
        "char": ch,
        "is_letter": False,
        "key_letter": None,
        "shift": None,
        "old_position": None,
        "new_position": None,
        "result": ch,
    }


def caesar_steps(text, key, decrypt=False):
    """
    Explain caesar_encrypt (or caesar_decrypt when decrypt=True) one
    character at a time. Returns a list of step dictionaries.
    """
    _validate_text(text)
    shift = validate_caesar_key(key)
    direction = -1 if decrypt else 1

    steps = []
    for ch in text:
        if _is_letter(ch):
            steps.append(_letter_step(ch, shift, direction))
        else:
            steps.append(_non_letter_step(ch))
    return steps


def vigenere_steps(text, key, decrypt=False):
    """
    Explain vigenere_encrypt (or vigenere_decrypt when decrypt=True) one
    character at a time. Returns a list of step dictionaries.
    """
    _validate_text(text)
    key = validate_vigenere_key(key)
    direction = -1 if decrypt else 1

    steps = []
    key_index = 0
    for ch in text:
        if _is_letter(ch):
            key_letter = key[key_index % len(key)]
            shift = ord(key_letter) - ord("A")
            steps.append(_letter_step(ch, shift, direction, key_letter))
            key_index += 1                     # advance ONLY on letters
        else:
            steps.append(_non_letter_step(ch))
    return steps
