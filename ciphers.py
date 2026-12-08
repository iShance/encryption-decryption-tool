ALPHABET_SIZE = 26

EMPTY_TEXT_MSG = "Please enter text to encrypt/decrypt."
EMPTY_KEY_MSG = "Please enter a key."
CAESAR_KEY_MSG = "Caesar key must be a whole number between 1 and 25."
VIGENERE_KEY_MSG = "Vigenère key must contain letters only (A–Z)."


def _is_upper(ch):
    return "A" <= ch <= "Z"


def _is_lower(ch):
    return "a" <= ch <= "z"


def _is_letter(ch):
    return _is_upper(ch) or _is_lower(ch)


def _shift_letter(ch, shift):
    if _is_upper(ch):
        base = ord("A")
    elif _is_lower(ch):
        base = ord("a")
    else:
        return ch

    position = ord(ch) - base
    new_position = (position + shift) % ALPHABET_SIZE
    return chr(base + new_position)


def _validate_text(text):
    if text is None or str(text).strip() == "":
        raise ValueError(EMPTY_TEXT_MSG)


def _clean_key(key):
    if key is None:
        raise ValueError(EMPTY_KEY_MSG)
    key = str(key).strip()
    if key == "":
        raise ValueError(EMPTY_KEY_MSG)
    return key


def validate_caesar_key(key):
    key = _clean_key(key)

    if not (key.isascii() and key.isdigit()):
        raise ValueError(CAESAR_KEY_MSG)

    shift = int(key)
    if shift < 1 or shift > 25:
        raise ValueError(CAESAR_KEY_MSG)
    return shift


def validate_vigenere_key(key):
    key = _clean_key(key)

    # check before upper(), because "ß".upper() is "SS"
    for ch in key:
        if not (_is_upper(ch) or _is_lower(ch)):
            raise ValueError(VIGENERE_KEY_MSG)
    return key.upper()


def caesar_encrypt(text, key):
    _validate_text(text)
    shift = validate_caesar_key(key)
    return "".join(_shift_letter(ch, shift) for ch in text)


def caesar_decrypt(text, key):
    _validate_text(text)
    shift = validate_caesar_key(key)
    return "".join(_shift_letter(ch, -shift) for ch in text)


def _vigenere(text, key, direction):
    _validate_text(text)
    key = validate_vigenere_key(key)

    result = []
    key_index = 0

    for ch in text:
        if _is_upper(ch) or _is_lower(ch):
            key_letter = key[key_index % len(key)]
            shift = ord(key_letter) - ord("A")
            result.append(_shift_letter(ch, direction * shift))
            key_index += 1  # only letters move the key forward
        else:
            result.append(ch)

    return "".join(result)


def vigenere_encrypt(text, key):
    return _vigenere(text, key, direction=1)


def vigenere_decrypt(text, key):
    return _vigenere(text, key, direction=-1)


def _letter_step(ch, shift, direction, key_letter=None):
    old_position = ord(ch.upper()) - ord("A")
    new_position = (old_position + direction * shift) % ALPHABET_SIZE
    return {
        "char": ch,
        "is_letter": True,
        "key_letter": key_letter,
        "shift": shift,
        "old_position": old_position,
        "new_position": new_position,
        "result": _shift_letter(ch, direction * shift),
    }


def _non_letter_step(ch):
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
            key_index += 1
        else:
            steps.append(_non_letter_step(ch))
    return steps
