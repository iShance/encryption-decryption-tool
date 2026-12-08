"""
test_ciphers.py
===============
Unit tests for ciphers.py (Caesar and Vigenère).

Run with:  python -m unittest test_ciphers.py -v
"""

import unittest

from ciphers import (
    caesar_encrypt, caesar_decrypt,
    vigenere_encrypt, vigenere_decrypt,
    caesar_steps, vigenere_steps,
    EMPTY_TEXT_MSG, EMPTY_KEY_MSG, CAESAR_KEY_MSG, VIGENERE_KEY_MSG,
)


def join_results(steps):
    """Rebuild the output text from a list of steps."""
    return "".join(step["result"] for step in steps)


class TestCaesarCipher(unittest.TestCase):
    """Tests for the Caesar cipher."""

    # 1. Encrypting normal text gives the known correct result
    def test_encrypt_known_result(self):
        self.assertEqual(caesar_encrypt("HELLO", 3), "KHOOR")

    # 2. Decrypting recovers the original message
    def test_decrypt_recovers_original(self):
        self.assertEqual(caesar_decrypt("KHOOR", 3), "HELLO")

        message = "Meet me at 10:30, near the library!"
        encrypted = caesar_encrypt(message, 7)
        self.assertEqual(caesar_decrypt(encrypted, 7), message)

    # 3. Different keys give different ciphertext
    def test_different_keys_give_different_ciphertext(self):
        self.assertEqual(caesar_encrypt("HELLO", 1), "IFMMP")
        self.assertNotEqual(caesar_encrypt("HELLO", 3), caesar_encrypt("HELLO", 4))

    # 4. Empty input raises ValueError (with the exact message)
    def test_empty_text_raises_error(self):
        for text in ["", "   ", "\n"]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError) as ctx:
                    caesar_encrypt(text, 3)
                self.assertEqual(str(ctx.exception), EMPTY_TEXT_MSG)
        with self.assertRaises(ValueError):
            caesar_decrypt("", 3)

    # 5. Invalid key raises ValueError (with the exact message)
    def test_invalid_key_raises_error(self):
        for bad_key in [0, 26, "0", "26", "abc", "3.5", "-3", "3a"]:
            with self.subTest(key=bad_key):
                with self.assertRaises(ValueError) as ctx:
                    caesar_encrypt("HELLO", bad_key)
                self.assertEqual(str(ctx.exception), CAESAR_KEY_MSG)

    def test_empty_key_raises_error(self):
        for empty_key in ["", "   ", None]:
            with self.subTest(key=empty_key):
                with self.assertRaises(ValueError) as ctx:
                    caesar_encrypt("HELLO", empty_key)
                self.assertEqual(str(ctx.exception), EMPTY_KEY_MSG)

    # Extra: mixed case, spaces, digits and punctuation are preserved
    def test_preserves_case_and_punctuation(self):
        self.assertEqual(caesar_encrypt("Hello, World! 123", 3), "Khoor, Zruog! 123")

    # Extra: letters wrap around from Z back to A
    def test_wraps_around_alphabet(self):
        self.assertEqual(caesar_encrypt("xyz XYZ", 3), "abc ABC")
        self.assertEqual(caesar_decrypt("abc ABC", 3), "xyz XYZ")

    # Extra: boundary keys 1 and 25 are valid; whitespace around the key is stripped
    def test_valid_key_formats(self):
        self.assertEqual(caesar_encrypt("A", 1), "B")
        self.assertEqual(caesar_encrypt("A", "25"), "Z")
        self.assertEqual(caesar_encrypt("HELLO", " 3 "), "KHOOR")


class TestVigenereCipher(unittest.TestCase):
    """Tests for the Vigenère cipher."""

    # 1. Encrypting normal text gives the known correct result
    def test_encrypt_known_result(self):
        self.assertEqual(vigenere_encrypt("ATTACKATDAWN", "LEMON"), "LXFOPVEFRNHR")

    # 2. Decrypting recovers the original message
    def test_decrypt_recovers_original(self):
        self.assertEqual(vigenere_decrypt("LXFOPVEFRNHR", "LEMON"), "ATTACKATDAWN")

        message = "Meet me at 10:30, near the library!"
        encrypted = vigenere_encrypt(message, "SECRET")
        self.assertEqual(vigenere_decrypt(encrypted, "SECRET"), message)

    # 3. Different keys give different ciphertext
    def test_different_keys_give_different_ciphertext(self):
        self.assertEqual(vigenere_encrypt("ATTACKATDAWN", "KEY"), "KXRKGIKXBKAL")
        self.assertNotEqual(vigenere_encrypt("ATTACKATDAWN", "LEMON"),
                            vigenere_encrypt("ATTACKATDAWN", "KEY"))

    # 4. Empty input raises ValueError (with the exact message)
    def test_empty_text_raises_error(self):
        for text in ["", "   "]:
            with self.subTest(text=text):
                with self.assertRaises(ValueError) as ctx:
                    vigenere_encrypt(text, "LEMON")
                self.assertEqual(str(ctx.exception), EMPTY_TEXT_MSG)
        with self.assertRaises(ValueError):
            vigenere_decrypt("", "LEMON")

    # 5. Invalid key raises ValueError (with the exact message)
    def test_invalid_key_raises_error(self):
        # "ß" and "ı" are not A-Z, even though they become "SS" / "I" when uppercased
        for bad_key in ["key1", "a b", "LEM-ON", "123", "café", "ß", "ı"]:
            with self.subTest(key=bad_key):
                with self.assertRaises(ValueError) as ctx:
                    vigenere_encrypt("HELLO", bad_key)
                self.assertEqual(str(ctx.exception), VIGENERE_KEY_MSG)

    def test_empty_key_raises_error(self):
        for empty_key in ["", "   ", None]:
            with self.subTest(key=empty_key):
                with self.assertRaises(ValueError) as ctx:
                    vigenere_encrypt("HELLO", empty_key)
                self.assertEqual(str(ctx.exception), EMPTY_KEY_MSG)

    # Extra: mixed case and punctuation are preserved
    def test_preserves_case_and_punctuation(self):
        self.assertEqual(vigenere_encrypt("Attack at Dawn!", "LEMON"), "Lxfopv ef Rnhr!")
        self.assertEqual(vigenere_decrypt("Lxfopv ef Rnhr!", "LEMON"), "Attack at Dawn!")

    # Extra: spaces/punctuation do NOT advance the key position
    def test_non_letters_do_not_advance_key(self):
        # Same letters as "ATTACKATDAWN", so the letters must encrypt identically
        self.assertEqual(vigenere_encrypt("ATTACK AT DAWN", "LEMON"), "LXFOPV EF RNHR")

    # Extra: the key is case-insensitive and surrounding whitespace is stripped
    def test_key_case_insensitive_and_stripped(self):
        expected = vigenere_encrypt("ATTACKATDAWN", "LEMON")
        self.assertEqual(vigenere_encrypt("ATTACKATDAWN", "lemon"), expected)
        self.assertEqual(vigenere_encrypt("ATTACKATDAWN", "  LeMoN  "), expected)


class TestStepByStep(unittest.TestCase):
    """Tests for the step functions used by the "Show Steps" panel."""

    MESSAGE = "Attack at Dawn! xyz 123"

    # The steps must always produce exactly what the real Caesar cipher produces
    def test_caesar_steps_match_real_cipher(self):
        encrypted = caesar_encrypt(self.MESSAGE, 3)
        self.assertEqual(join_results(caesar_steps(self.MESSAGE, 3)), encrypted)
        self.assertEqual(join_results(caesar_steps(encrypted, 3, decrypt=True)),
                         caesar_decrypt(encrypted, 3))

    # The steps must always produce exactly what the real Vigenère cipher produces
    def test_vigenere_steps_match_real_cipher(self):
        encrypted = vigenere_encrypt(self.MESSAGE, "LEMON")
        self.assertEqual(join_results(vigenere_steps(self.MESSAGE, "LEMON")), encrypted)
        self.assertEqual(join_results(vigenere_steps(encrypted, "LEMON", decrypt=True)),
                         vigenere_decrypt(encrypted, "LEMON"))

    # The numbers shown in the panel are correct, including wrap-around
    def test_step_numbers(self):
        step = caesar_steps("Z", 3)[0]
        self.assertEqual((step["old_position"], step["shift"], step["new_position"], step["result"]),
                         (25, 3, 2, "C"))
        step = caesar_steps("C", 3, decrypt=True)[0]
        self.assertEqual((step["old_position"], step["new_position"], step["result"]), (2, 25, "Z"))
        step = vigenere_steps("A", "L")[0]
        self.assertEqual((step["key_letter"], step["shift"], step["result"]), ("L", 11, "L"))

    # Vigenère: a space gets no key letter, and the key continues after it
    def test_vigenere_steps_skip_non_letters(self):
        key_letters = [step["key_letter"] for step in vigenere_steps("AT TA", "ab")]
        self.assertEqual(key_letters, ["A", "B", None, "A", "B"])

    # The step functions validate input exactly like the real cipher
    def test_steps_validate_input(self):
        with self.assertRaises(ValueError):
            caesar_steps("", 3)
        with self.assertRaises(ValueError):
            caesar_steps("HELLO", 26)
        with self.assertRaises(ValueError):
            vigenere_steps("HELLO", "key1")


if __name__ == "__main__":
    unittest.main(verbosity=2)
