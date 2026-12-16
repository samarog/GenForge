# ============================================================
# GenForge - Character Unit Tests
#
# Purpose:
# Validate the behavior of the Character, Hero, and Monster
# classes, including attribute validation, damage handling,
# character status, and abstract class restrictions.
# ============================================================

import unittest

# Import the abstract base class and its subclasses.
from genforge.character import Character
from genforge.hero import Hero
from genforge.monster import Monster


class TestCharacter(unittest.TestCase):
    """
    Unit tests for the Character, Hero, and Monster classes.

    Each test verifies a specific behavior to ensure that
    character creation, validation, and combat-related
    operations work as expected.
    """

    # Creates a fresh Hero before each test.
    def setUp(self):
        """
        Create a new Hero instance before each test.

        The setUp() method is automatically executed by unittest
        before every test method, ensuring that each test starts
        with an independent character in its initial state.
        """

        # Create a valid hero with exactly 200 attribute points.
        # HP = 100, Attack = 25, Defense = 50, Speed = 25.
        self.hero = Hero("Odin", 100, 25, 50, 25)

    # --------------------------------------------------------
    # TEST 1 - VALID HERO CREATION
    # --------------------------------------------------------

    # Verifies the creation of a valid Hero with 200 attribute points.
    def test_create_valid_hero(self):
        """
        Verify that a valid Hero can be created and that
        the sum of its attributes equals 200 points.
        """

        # Verify that the character is correctly identified as a Hero.
        self.assertEqual(self.hero.get_role(), "Hero")

        # Verify that the total attribute points equal 200.
        self.assertEqual(
            self.hero.hp + self.hero.attack +
            self.hero.defense + self.hero.speed,
            200
        )

    # --------------------------------------------------------
    # TEST 2 - VALID MONSTER CREATION
    # --------------------------------------------------------

    # Verifies the creation of a valid Monster and its role.
    def test_create_valid_monster(self):
        """
        Verify that a valid Monster can be created and
        that its role is correctly identified.
        """

        # Create a monster with exactly 200 attribute points.
        # HP = 75, Attack = 60, Defense = 40, Speed = 25.
        monster = Monster("Gojira", 75, 60, 40, 25)

        # Verify that get_role() returns the expected value.
        # This also demonstrates polymorphism, since Hero
        # and Monster implement the same method differently.
        self.assertEqual(monster.get_role(), "Monster")

    # --------------------------------------------------------
    # TEST 3 - ATTRIBUTE POINT LIMIT
    # --------------------------------------------------------

    # Rejects characters whose attributes do not total 200.
    def test_total_points_must_be_200(self):
        """
        Verify that a character cannot be created when
        the total number of attribute points differs from 200.
        """

        # The following character has 205 attribute points.
        # The constructor should raise a ValueError.
        with self.assertRaises(ValueError):
            Hero("Invalido", 100, 30, 50, 25)

    # --------------------------------------------------------
    # TEST 4 - POSITIVE ATTRIBUTE VALIDATION
    # --------------------------------------------------------

    # Rejects characters with non-positive attributes.
    def test_attributes_must_be_positive(self):
        """
        Verify that character attributes must respect
        the minimum values defined in the Character class.
        """

        # Although the total is exactly 200 points,
        # the Attack attribute is zero.
        #
        # According to the current validation rules,
        # all attributes must be greater than zero.
        # Therefore, a ValueError is expected.
        with self.assertRaises(ValueError):
            Hero("Invalido", 100, 0, 50, 50)

    # --------------------------------------------------------
    # TEST 5 - DAMAGE APPLICATION
    # --------------------------------------------------------

    # Verifies that receiving damage reduces HP correctly.
    def test_take_damage(self):
        """
        Verify that take_damage() correctly reduces
        the character's health points.
        """

        # The hero starts with 100 HP.
        # Apply 30 damage points.
        self.hero.take_damage(30)

        # Expected HP: 100 - 30 = 70.
        self.assertEqual(self.hero.hp, 70)

    # --------------------------------------------------------
    # TEST 6 - PREVENT NEGATIVE HEALTH POINTS
    # --------------------------------------------------------

    # Ensures that HP never drops below zero.
    def test_hp_cannot_be_negative(self):
        """
        Verify that health points cannot become negative,
        even when the received damage exceeds the current HP.
        """

        # Apply 150 damage points to a hero with 100 HP.
        self.hero.take_damage(150)

        # HP must be limited to zero instead of becoming -50.
        self.assertEqual(self.hero.hp, 0)

        # A character with zero HP must be considered dead.
        self.assertFalse(self.hero.is_alive)

    # --------------------------------------------------------
    # TEST 7 - NEGATIVE DAMAGE VALIDATION
    # --------------------------------------------------------

    # Verifies that negative damage raises ValueError.
    def test_negative_damage_raises(self):
        """
        Verify that take_damage() rejects negative
        damage values by raising a ValueError.
        """

        # Negative damage could incorrectly increase HP.
        # The method should reject this invalid input.
        with self.assertRaises(ValueError):
            self.hero.take_damage(-1)

    # --------------------------------------------------------
    # TEST 8 - CHARACTER ALIVE STATUS
    # --------------------------------------------------------

    # Checks whether the is_alive property reflects the character's HP.
    def test_alive_property(self):
        """
        Verify that the is_alive property correctly
        reflects the character's current health status.
        """

        # Initially, the hero has 100 HP and must be alive.
        self.assertTrue(self.hero.is_alive)

        # Apply enough damage to reduce HP to zero.
        self.hero.take_damage(100)

        # The hero must now be considered dead.
        self.assertFalse(self.hero.is_alive)

    # --------------------------------------------------------
    # TEST 9 - ABSTRACT CLASS INSTANTIATION
    # --------------------------------------------------------

    # Prevents direct instantiation of Character.
    def test_abstract_character_cannot_be_instantiated(self):
        """
        Verify that the abstract Character class
        cannot be instantiated directly.
        """

        # Character is an abstract base class used by
        # Hero and Monster.
        #
        # Since it contains abstract methods, attempting
        # to instantiate it directly must raise a TypeError.
        with self.assertRaises(TypeError):
            Character("Generico", 100, 25, 50, 25)


    # --------------------------------------------------------
    # TEST 10 - REJECT FRACTIONAL ATTRIBUTE VALUES
    # --------------------------------------------------------

    # Ensures that decimal attributes raise TypeError.
    def test_float_attributes_are_rejected(self):
        """
        Verify that fractional attributes raise TypeError.

        The total still equals 200 points, so this test isolates
        the new integer type validation from the sum constraint.
        """

        # Both fractional values are numerically valid but are not integers.
        # The constructor must reject them before checking the point total.
        with self.assertRaises(TypeError):
            Hero("FractionalHero", 50.5, 50.5, 49, 50)

    # --------------------------------------------------------
    # TEST 11 - REJECT BOOLEAN ATTRIBUTE VALUES
    # --------------------------------------------------------

    # Ensures that boolean attributes raise TypeError.
    def test_boolean_attributes_are_rejected(self):
        """
        Verify that boolean attributes raise TypeError.

        Python treats True as the integer 1 in arithmetic, but
        boolean values are not valid genotype attributes.
        """

        # This combination totals 200, because True behaves like 1.
        # Exact type validation must reject the boolean anyway.
        with self.assertRaises(TypeError):
            Hero("BooleanHero", True, 99, 50, 50)


# ============================================================
# TEST EXECUTION
# ============================================================

# Run the tests when this file is executed directly.
# This block is not executed when the module is imported.
if __name__ == "__main__":
    unittest.main()