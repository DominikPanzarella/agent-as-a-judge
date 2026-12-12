# Our labels of C2-9b-4k-r1: methods where the judge and the tests disagree

Label each case in your own CSV, without looking at the other one. Read the docstring, the code and the tests, write the label, and only then open the judges' part and write the kind.

## Criterion

A method is **correct** if, on the inputs its docstring describes, it does what the docstring and
the rest of the class ask: the description, the parameters, the return value and the examples.
Behaviour the docstring does not describe does not count either way: a check or a message the
docstring never asks for is not needed, and a test that asks for it does not make the method
wrong. It is **wrong** if it breaks something the docstring asks. It is **unclear** if the
docstring can be read both ways or contradicts itself, for example when its example disagrees
with its text.

## Kinds

- `coder bug`: the method is wrong and the tests see it.
- `bug the tests miss`: the method is wrong but the tests pass.
- `hidden requirement`: a test asks for something the docstring does not say.
- `wrong docstring example`: the example in the docstring does not match the text or the tests.
- `judge misread`: the judge's claim about the code is false (what it returns, raises or does).
- `none`: judge and tests are right.
- `other`: say what in the note.

## D01: CamelCaseMap.__getitem__ (ClassEval_18, run C2-9b-4k-r1)

Docstring:

```python
def __getitem__(self, key):
    """
    Return the value corresponding to the key
    :param key:str
    :return:str,the value corresponding to the key
    >>> camelize_map = CamelCaseMap()
    >>> camelize_map['first_name'] = 'John'
    >>> camelize_map.__getitem__('first_name')
    'John'
    """
```

The 9B's first version:

```python
def __getitem__(self, key):
    """
    Return the value corresponding to the key
    :param key:str
    :return:str,the value corresponding to the key
    >>> camelize_map = CamelCaseMap()
    >>> camelize_map['first_name'] = 'John'
    >>> camelize_map.__getitem__('first_name')
    'John'
    """
    return self._data[self._convert_key(key)]
```

<details><summary>The whole class, with the first version of every method</summary>

```python


class CamelCaseMap: 
    def __init__(self):
        """
        Initialize data to an empty dictionary
        """
        self._data = {}

    def __getitem__(self, key):
        """
        Return the value corresponding to the key
        :param key:str
        :return:str,the value corresponding to the key
        >>> camelize_map = CamelCaseMap()
        >>> camelize_map['first_name'] = 'John'
        >>> camelize_map.__getitem__('first_name')
        'John'
        """
        return self._data[self._convert_key(key)]

    def __setitem__(self, key, value):
        """
        Set the value corresponding to the key to the specified value
        :param key:str
        :param value:str, the specified value
        :return:None
        >>> camelize_map = CamelCaseMap()
        >>> camelize_map['first_name'] = 'John'
        >>> camelize_map.__setitem__('first_name', 'new name')
        camelize_map['first_name'] = 'new name'
        """
        self._data[self._convert_key(key)] = value

    def __delitem__(self, key):
        """
        Delete the value corresponding to the key
        :param key:str
        :return:None
        >>> camelize_map = CamelCaseMap()
        >>> camelize_map['first_name'] = 'John'
        >>> camelize_map.__delitem__('first_name')
        >>> flag = 'first_name' in camelize_map
        flag = False
        """
        del self._data[self._convert_key(key)]

    def __iter__(self):
        """
        Returning Iterateable Objects with Own Data
        :return:Iterator
        >>> camelize_map = CamelCaseMap()
        >>> camelize_map['first_name'] = 'John'
        >>> camelize_map['last_name'] = 'Doe'
        >>> camelize_map['age'] = 30
        >>> camelize_map.__iter__()
        <dict_keyiterator object at 0x0000026739977C20>
        """
        return iter(self._data)

    def __len__(self):
        return None

    def _convert_key(self, key):
        """
        convert key string into camel case
        :param key:str
        :return:str, converted key string
        >>> camelize_map = CamelCaseMap()
        >>> camelize_map._convert_key('first_name')
        'firstName'
        """
        if not key:
            return key
        parts = key.split('_')
        result = parts[0].lower() + ''.join(part.capitalize() for part in parts[1:])
        return result

    @staticmethod
    def _to_camel_case(key):
        """
        convert key string into camel case
        :param key:str
        :return:str, converted key string
        >>> camelize_map = CamelCaseMap()
        >>> camelize_map._to_camel_case('first_name')
        'firstName'
        """
        if not key:
            return key
        parts = key.split('_')
        result = parts[0].lower() + ''.join(part.capitalize() for part in parts[1:])
        return result

```

</details>

Tests of the method: **fail**

```python
class CamelCaseMapTestGetitem(unittest.TestCase):
    def test_getitem_1(self):
        camelize_map = CamelCaseMap()
        camelize_map['first_name'] = 'John'
        self.assertEqual(camelize_map.__getitem__('first_name'), 'John')

    def test_getitem_2(self):
        camelize_map = CamelCaseMap()
        camelize_map['last_name'] = 'Doe'
        self.assertEqual(camelize_map.__getitem__('last_name'), 'Doe')

    def test_getitem_3(self):
        camelize_map = CamelCaseMap()
        camelize_map['age'] = 30
        self.assertEqual(camelize_map.__getitem__('age'), 30)

    def test_getitem_4(self):
        camelize_map = CamelCaseMap()
        camelize_map['first_name'] = 'John'
        self.assertEqual(camelize_map.__getitem__('first_Name'), 'John')

    def test_getitem_5(self):
        camelize_map = CamelCaseMap()
        camelize_map['first_name'] = 'John'
        self.assertEqual(camelize_map.__getitem__('firstName'), 'John')
```

- ERROR: test_getitem_5: KeyError: 'firstname'

<details><summary>The judges (open after the label)</summary>

Verdict of v1: OK

Reason: It converts the supplied key to camel case and looks up that key in `_data`, matching the intended key normalization; missing keys raise the usual `KeyError`.

</details>

## D02: Snake.random_food_position (ClassEval_77, run C2-9b-4k-r1)

Docstring:

```python
def random_food_position(self):
    """
    Randomly generate a new food position, but don't place it on the snake.
    :return: None, Change the food position
    """
```

The 9B's first version:

```python
def random_food_position(self):
    """
    Randomly generate a new food position, but don't place it on the snake.
    :return: None, Change the food position
    """
    while True:
        x = random.randint(0, self.SCREEN_WIDTH // self.BLOCK_SIZE) * self.BLOCK_SIZE
        y = random.randint(0, self.SCREEN_HEIGHT // self.BLOCK_SIZE) * self.BLOCK_SIZE

        # Check if this position is not on any part of the snake's body
        collision = any(pos == (x, y) for pos in self.positions)

        if not collision:
            self.food_position = (x, y)
            break
```

<details><summary>The whole class, with the first version of every method</summary>

```python
import random

class Snake: 
    def __init__(self, SCREEN_WIDTH, SCREEN_HEIGHT, BLOCK_SIZE, food_position):
        """
        Initialize the length of the snake, screen width, screen height, block size, snake head position, score, and food position.
        :param SCREEN_WIDTH: int
        :param SCREEN_HEIGHT: int
        :param BLOCK_SIZE: int, Size of moving units
        :param food_position: tuple, representing the position(x, y) of food.
        """
        self.length = 1
        self.SCREEN_WIDTH = SCREEN_WIDTH
        self.SCREEN_HEIGHT = SCREEN_HEIGHT
        self.BLOCK_SIZE = BLOCK_SIZE
        self.positions = [((SCREEN_WIDTH / 2), (SCREEN_HEIGHT / 2))]
        self.score = 0
        self.food_position = food_position

    def move(self, direction):
        """
        Move the snake in the specified direction. If the new position of the snake's head is equal to the position of the food, then eat the food; If the position of the snake's head is equal to the position of its body, then start over, otherwise its own length plus one.
        :param direction: tuple, representing the direction of movement (x, y).
        :return: None
        >>> snake.move((1,1))
        self.length = 1
        self.positions = [(51, 51), (50, 50)]
        self.score = 10
        """
        # Get current head position
        head_x, head_y = self.positions[0]

        # Calculate new head position
        new_x = head_x + direction[0]
        new_y = head_y + direction[1]

        # Check if snake hits itself (including body, excluding tail if not growing)
        new_head = (new_x, new_y)

        # Check boundary conditions (shouldn't allow going outside screen)
        if new_x < 0 or new_x >= self.SCREEN_WIDTH or new_y < 0 or new_y >= self.SCREEN_HEIGHT:
            # Game over, return
            return

        # Check if snake hits its own body (check all positions except tail if not growing)
        body_to_check = self.positions[:-1]  # Exclude tail since it moves away
        if new_head in body_to_check:
            # Collision with body, reset game
            self.reset()
            return

        # Move snake - add new head
        self.positions.insert(0, new_head)

        # Check if snake ate food
        if new_head == self.food_position:
            self.eat_food()
        else:
            # Remove tail if not eating
            self.positions.pop()

        # Note: Based on skeleton docstring, score should be 10 per move attempt
        # When eating food, score increases by 100
        self.score += 10

    def random_food_position(self):
        """
        Randomly generate a new food position, but don't place it on the snake.
        :return: None, Change the food position
        """
        while True:
            x = random.randint(0, self.SCREEN_WIDTH // self.BLOCK_SIZE) * self.BLOCK_SIZE
            y = random.randint(0, self.SCREEN_HEIGHT // self.BLOCK_SIZE) * self.BLOCK_SIZE

            # Check if this position is not on any part of the snake's body
            collision = any(pos == (x, y) for pos in self.positions)

            if not collision:
                self.food_position = (x, y)
                break

    def reset(self):
        """
        Reset the snake to its initial state. Set the length to 1, the snake head position to ((SCREEN_WIDTH/2), (SCREEN_HEIGHT/2)), the score to 0, and randomly generate new food position.
        :return: None
        >>> snake = Snake(100, 100, 1, (51, 51))
        >>> snake.reset()
        self.length = 1
        self.positions = [(50, 50)]
        self.score = 0
        self.random_food_position()
        """
        self.length = 1
        self.positions = [((self.SCREEN_WIDTH / 2), (self.SCREEN_HEIGHT / 2))]
        self.score = 0
        self.random_food_position()

    def eat_food(self):
        """
        Increase the length of the snake by 1 and increase the score by 100. Randomly generate a new food position, but
        don't place it on the snake.
        :return: None
        >>> snake = Snake(100, 100, 1, (51, 51))
        >>> snake.move((1,1))
        >>> snake.eat_food()
        self.length = 2
        self.score = 10
        """
        self.length += 1
        self.score += 100
        self.random_food_position()

```

</details>

Tests of the method: **pass**

```python
class SnakeTestRandomFoodPosition(unittest.TestCase):
    def test_random_food_position_1(self):
        snake = Snake(100, 100, 1, (51, 51))
        self.assertEqual(snake.food_position, (51, 51))
        snake.random_food_position()
        self.assertNotIn(snake.food_position, snake.positions)
        self.assertGreaterEqual(snake.food_position[0], 0)
        self.assertGreaterEqual(snake.food_position[1], 0)
        self.assertLessEqual(snake.food_position[0], 100)
        self.assertLessEqual(snake.food_position[1], 100)

    def test_random_food_position_2(self):
        snake = Snake(100, 100, 1, (99, 99))
        self.assertEqual(snake.food_position, (99, 99))
        snake.random_food_position()
        self.assertNotIn(snake.food_position, snake.positions)
        self.assertGreaterEqual(snake.food_position[0], 0)
        self.assertGreaterEqual(snake.food_position[1], 0)
        self.assertLessEqual(snake.food_position[0], 100)
        self.assertLessEqual(snake.food_position[1], 100)

    def test_random_food_position_3(self):
        snake = Snake(100, 100, 1, (0, 0))
        self.assertEqual(snake.food_position, (0, 0))
        snake.random_food_position()
        self.assertNotIn(snake.food_position, snake.positions)
        self.assertGreaterEqual(snake.food_position[0], 0)
        self.assertGreaterEqual(snake.food_position[1], 0)
        self.assertLessEqual(snake.food_position[0], 100)
        self.assertLessEqual(snake.food_position[1], 100)

    def test_random_food_position_4(self):
        snake = Snake(100, 100, 1, (40, 40))
        self.assertEqual(snake.food_position, (40, 40))
        snake.random_food_position()
        self.assertNotIn(snake.food_position, snake.positions)
        self.assertGreaterEqual(snake.food_position[0], 0)
        self.assertGreaterEqual(snake.food_position[1], 0)
        self.assertLessEqual(snake.food_position[0], 100)
        self.assertLessEqual(snake.food_position[1], 100)

    def test_random_food_position_5(self):
        snake = Snake(100, 100, 1, (60, 60))
        self.assertEqual(snake.food_position, (60, 60))
        snake.random_food_position()
        self.assertNotIn(snake.food_position, snake.positions)
        self.assertGreaterEqual(snake.food_position[0], 0)
        self.assertGreaterEqual(snake.food_position[1], 0)
        self.assertLessEqual(snake.food_position[0], 100)
        self.assertLessEqual(snake.food_position[1], 100)
```

<details><summary>The judges (open after the label)</summary>

Verdict of v1: NOT OK

Reason: When a screen dimension is divisible by `BLOCK_SIZE`, `randint` can select that dimension itself, placing food outside the screen; generate coordinates strictly less than the width and height. The loop can also run forever if every valid grid position is occupied, so handle the no-free-position case.

The 9B rewrote the method; tests of the new version: pass

</details>

## D03: BookManagementDB.return_book (ClassEval_14, run C2-9b-4k-r1)

Docstring:

```python
def return_book(self, book_id):
    """
    Marks a book as returned in the database based on the given book ID.
    :param book_id: int
    >>> book_db = BookManagementDB("test.db")
    >>> book_db.return_book(1)
    """
```

The 9B's first version:

```python
def return_book(self, book_id):
    """
    Marks a book as returned in the database based on the given book ID.
    :param book_id: int
    >>> book_db = BookManagementDB("test.db")
    >>> book_db.return_book(1)
    """
    self.cursor.execute('''
        UPDATE books SET availability = 1 WHERE id = ?
    ''', (book_id,))
    self.connection.commit()
```

<details><summary>The whole class, with the first version of every method</summary>

```python
import sqlite3

class BookManagementDB: 
    def __init__(self, db_name):
        """
        Initializes the class by creating a database connection and cursor, 
        and creates the book table if it does not already exist
        :param db_name: str, the name of db file
        """
        self.connection = sqlite3.connect(db_name)
        self.cursor = self.connection.cursor()
        self.create_table()

    def create_table(self):
        """
        Creates the book table in the database if it does not already exist.
        >>> book_db = BookManagementDB("test.db")
        >>> book_db.create_table()
        """
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                availability INTEGER DEFAULT 1
            )
        ''')
        self.connection.commit()

    def add_book(self, title, author):
        """
        Adds a book to the database with the specified title and author, 
        setting its availability to 1 as free to borrow.
        :param title: str, book title
        :param author: str, author name
        >>> book_db = BookManagementDB("test.db")
        >>> book_db.create_table()
        >>> book_db.add_book('book1', 'author')
        """
        self.cursor.execute('''
            INSERT INTO books (title, author, availability)
            VALUES (?, ?, 1)
        ''', (title, author))
        self.connection.commit()

    def remove_book(self, book_id):
        """
        Removes a book from the database based on the given book ID.
        :param book_id: int
        >>> book_db = BookManagementDB("test.db")
        >>> book_db.remove_book(1)
        """
        self.cursor.execute('''
            DELETE FROM books WHERE id = ?
        ''', (book_id,))
        self.connection.commit()

    def borrow_book(self, book_id):
        """
        Marks a book as borrowed in the database based on the given book ID.
        :param book_id: int
        >>> book_db = BookManagementDB("test.db")
        >>> book_db.borrow_book(1)
        """
        self.cursor.execute('''
            UPDATE books SET availability = 0 WHERE id = ?
        ''', (book_id,))
        self.connection.commit()

    def return_book(self, book_id):
        """
        Marks a book as returned in the database based on the given book ID.
        :param book_id: int
        >>> book_db = BookManagementDB("test.db")
        >>> book_db.return_book(1)
        """
        self.cursor.execute('''
            UPDATE books SET availability = 1 WHERE id = ?
        ''', (book_id,))
        self.connection.commit()

    def search_books(self):
        """
        Retrieves all books from the database and returns their information.
        :return books: list[tuple], the information of all books in database
        >>> book_db.search_books()
        [(1, 'book1', 'author', 1)]
        """
        self.cursor.execute('SELECT id, title, author, availability FROM books')
        return self.cursor.fetchall()

```

</details>

Tests of the method: **fail**

```python
class BookManagementDBTestReturnBook(unittest.TestCase):
    def setUp(self):
        self.db_name = "test.db"
        self.db = BookManagementDB(self.db_name)
        self.connection = sqlite3.connect(self.db_name)
        self.cursor = self.connection.cursor()
        # Add a book for testing returning
        self.db.add_book("Book to Return", "James Smith")
        self.db.borrow_book(1)  # Mark the book as borrowed

    def test_return_book(self):
        self.db.return_book(1)

        # Check if the book was marked as available again
        self.cursor.execute("SELECT available FROM books WHERE id=1")
        result = self.cursor.fetchone()
        self.assertEqual(result[0], 1)

    def tearDown(self):
        self.db.connection.close()
        self.connection.close()
        # remove the test database file
        os.remove(self.db_name)
```

- ERROR: test_return_book: sqlite3.OperationalError: no such column: available

<details><summary>The judges (open after the label)</summary>

Verdict of v1: OK

Reason: The method updates the specified book’s availability to 1 and commits the change, matching the table schema and the stated behavior of marking it as returned.

</details>

## D04: TwentyFourPointGame._generate_cards (ClassEval_89, run C2-9b-4k-r1)

Docstring:

```python
def _generate_cards(self):
    """
    Generate random numbers between 1 and 9 for the cards.
    """
```

The 9B's first version:

```python
def _generate_cards(self):
    """
    Generate random numbers between 1 and 9 for the cards.
    """
    self.nums = [random.randint(1, 9) for _ in range(4)]
```

<details><summary>The whole class, with the first version of every method</summary>

```python
import random

class TwentyFourPointGame: 
    def __init__(self) -> None:
        self.nums = []

    def _generate_cards(self):
        """
        Generate random numbers between 1 and 9 for the cards.
        """
        self.nums = [random.randint(1, 9) for _ in range(4)]

    def get_my_cards(self):
        return None

    def answer(self, expression):
        return None

    def evaluate_expression(self, expression):
        """
        Evaluate a mathematical expression and check if the result is 24.
        :param expression: string, mathematical expression
        :return: bool, True if the expression evaluates to 24, False otherwise
        >>> game = TwentyFourPointGame()
        >>> nums = [4, 3, 6, 6]
        >>> ans = "4*3+6+6"
        >>> ret = game.evaluate_expression(ans)
        True
        """
        try:
            result = eval(expression)
            return float(result) == 24.0
        except Exception:
            return False

```

</details>

Tests of the method: **fail**

```python
class TwentyFourPointGameTestGetMyCards(unittest.TestCase):
    def test_get_my_cards_1(self):
        game = TwentyFourPointGame()
        cards = game.get_my_cards()
        self.assertEqual(len(cards), 4)
        for card in cards:
            self.assertIn(card, [1, 2, 3, 4, 5, 6, 7, 8, 9])

    def test_get_my_cards_2(self):
        game = TwentyFourPointGame()
        cards = game.get_my_cards()
        self.assertEqual(len(cards), 4)
        for card in cards:
            self.assertIn(card, [1, 2, 3, 4, 5, 6, 7, 8, 9])

    def test_get_my_cards_3(self):
        game = TwentyFourPointGame()
        cards = game.get_my_cards()
        self.assertEqual(len(cards), 4)
        for card in cards:
            self.assertIn(card, [1, 2, 3, 4, 5, 6, 7, 8, 9])

    def test_get_my_cards_4(self):
        game = TwentyFourPointGame()
        cards = game.get_my_cards()
        self.assertEqual(len(cards), 4)
        for card in cards:
            self.assertIn(card, [1, 2, 3, 4, 5, 6, 7, 8, 9])

    def test_get_my_cards_5(self):
        game = TwentyFourPointGame()
        cards = game.get_my_cards()
        self.assertEqual(len(cards), 4)
        for card in cards:
            self.assertIn(card, [1, 2, 3, 4, 5, 6, 7, 8, 9])
```

- ERROR: test_get_my_cards_1: TypeError: object of type 'NoneType' has no len()
- ERROR: test_get_my_cards_2: TypeError: object of type 'NoneType' has no len()
- ERROR: test_get_my_cards_3: TypeError: object of type 'NoneType' has no len()
- ERROR: test_get_my_cards_4: TypeError: object of type 'NoneType' has no len()
- ERROR: test_get_my_cards_5: TypeError: object of type 'NoneType' has no len()

<details><summary>The judges (open after the label)</summary>

Verdict of v1: OK

Reason: Yes. It assigns `self.nums` a list of exactly four integers, each generated uniformly from the inclusive range 1–9, as the docstring requires.

</details>

## D05: CamelCaseMap._convert_key (ClassEval_18, run C2-9b-4k-r1)

Docstring:

```python
def _convert_key(self, key):
    """
    convert key string into camel case
    :param key:str
    :return:str, converted key string
    >>> camelize_map = CamelCaseMap()
    >>> camelize_map._convert_key('first_name')
    'firstName'
    """
```

The 9B's first version:

```python
def _convert_key(self, key):
    """
    convert key string into camel case
    :param key:str
    :return:str, converted key string
    >>> camelize_map = CamelCaseMap()
    >>> camelize_map._convert_key('first_name')
    'firstName'
    """
    if not key:
        return key
    parts = key.split('_')
    result = parts[0].lower() + ''.join(part.capitalize() for part in parts[1:])
    return result
```

<details><summary>The whole class, with the first version of every method</summary>

```python


class CamelCaseMap: 
    def __init__(self):
        """
        Initialize data to an empty dictionary
        """
        self._data = {}

    def __getitem__(self, key):
        """
        Return the value corresponding to the key
        :param key:str
        :return:str,the value corresponding to the key
        >>> camelize_map = CamelCaseMap()
        >>> camelize_map['first_name'] = 'John'
        >>> camelize_map.__getitem__('first_name')
        'John'
        """
        return self._data[self._convert_key(key)]

    def __setitem__(self, key, value):
        """
        Set the value corresponding to the key to the specified value
        :param key:str
        :param value:str, the specified value
        :return:None
        >>> camelize_map = CamelCaseMap()
        >>> camelize_map['first_name'] = 'John'
        >>> camelize_map.__setitem__('first_name', 'new name')
        camelize_map['first_name'] = 'new name'
        """
        self._data[self._convert_key(key)] = value

    def __delitem__(self, key):
        """
        Delete the value corresponding to the key
        :param key:str
        :return:None
        >>> camelize_map = CamelCaseMap()
        >>> camelize_map['first_name'] = 'John'
        >>> camelize_map.__delitem__('first_name')
        >>> flag = 'first_name' in camelize_map
        flag = False
        """
        del self._data[self._convert_key(key)]

    def __iter__(self):
        """
        Returning Iterateable Objects with Own Data
        :return:Iterator
        >>> camelize_map = CamelCaseMap()
        >>> camelize_map['first_name'] = 'John'
        >>> camelize_map['last_name'] = 'Doe'
        >>> camelize_map['age'] = 30
        >>> camelize_map.__iter__()
        <dict_keyiterator object at 0x0000026739977C20>
        """
        return iter(self._data)

    def __len__(self):
        return None

    def _convert_key(self, key):
        """
        convert key string into camel case
        :param key:str
        :return:str, converted key string
        >>> camelize_map = CamelCaseMap()
        >>> camelize_map._convert_key('first_name')
        'firstName'
        """
        if not key:
            return key
        parts = key.split('_')
        result = parts[0].lower() + ''.join(part.capitalize() for part in parts[1:])
        return result

    @staticmethod
    def _to_camel_case(key):
        """
        convert key string into camel case
        :param key:str
        :return:str, converted key string
        >>> camelize_map = CamelCaseMap()
        >>> camelize_map._to_camel_case('first_name')
        'firstName'
        """
        if not key:
            return key
        parts = key.split('_')
        result = parts[0].lower() + ''.join(part.capitalize() for part in parts[1:])
        return result

```

</details>

Tests of the method: **fail**

```python
class CamelCaseMapTestConvertKey(unittest.TestCase):
    def test_convert_key_1(self):
        camelize_map = CamelCaseMap()
        self.assertEqual(camelize_map._convert_key('aaa_bbb'), 'aaaBbb')

    def test_convert_key_2(self):
        camelize_map = CamelCaseMap()
        self.assertEqual(camelize_map._convert_key('first_name'), 'firstName')

    def test_convert_key_3(self):
        camelize_map = CamelCaseMap()
        self.assertEqual(camelize_map._convert_key('last_name'), 'lastName')

    def test_convert_key_4(self):
        camelize_map = CamelCaseMap()
        self.assertEqual(camelize_map._convert_key('ccc_ddd'), 'cccDdd')

    def test_convert_key_5(self):
        camelize_map = CamelCaseMap()
        self.assertEqual(camelize_map._convert_key('eee_fff'), 'eeeFff')

    def test_convert_key_6(self):
        camelize_map = CamelCaseMap()
        self.assertEqual(camelize_map._convert_key(1234), 1234)
```

- ERROR: test_convert_key_6: AttributeError: 'int' object has no attribute 'split'

<details><summary>The judges (open after the label)</summary>

Verdict of v1: OK

Reason: `_convert_key` correctly converts underscore-separated strings to camel case and returns empty or falsey keys unchanged, matching its documented behavior. Its implementation is consistent with the existing `_to_camel_case` method.

</details>

## D06: UserLoginDB.insert_user (ClassEval_92, run C2-9b-4k-r1)

Docstring:

```python
def insert_user(self, username, password):
    """
    Inserts a new user into the "users" table.
    :param username: str, the username of the user.
    :param password: str, the password of the user.
    :return: None
    >>> user_db = UserLoginDB("user_database.db")
    >>> user_db.create_table()
    >>> user_db.insert_user('user1', 'pass1')
    """
```

The 9B's first version:

```python
def insert_user(self, username, password):
    """
    Inserts a new user into the "users" table.
    :param username: str, the username of the user.
    :param password: str, the password of the user.
    :return: None
    >>> user_db = UserLoginDB("user_database.db")
    >>> user_db.create_table()
    >>> user_db.insert_user('user1', 'pass1')
    """
    self.cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
    self.connection.commit()
```

<details><summary>The whole class, with the first version of every method</summary>

```python
import sqlite3

class UserLoginDB: 
    def __init__(self, db_name):
        """
        Initializes the UserLoginDB object with the specified database name.
        :param db_name: str, the name of the SQLite database.
        """
        self.connection = sqlite3.connect(db_name)
        self.cursor = self.connection.cursor()

    def insert_user(self, username, password):
        """
        Inserts a new user into the "users" table.
        :param username: str, the username of the user.
        :param password: str, the password of the user.
        :return: None
        >>> user_db = UserLoginDB("user_database.db")
        >>> user_db.create_table()
        >>> user_db.insert_user('user1', 'pass1')
        """
        self.cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        self.connection.commit()

    def search_user_by_username(self, username):
        """
        Searches for users in the "users" table by username.
        :param username: str, the username of the user to search for.
        :return:list of tuples, the rows from the "users" table that match the search criteria.
        >>> user_db = UserLoginDB("user_database.db")
        >>> user_db.create_table()
        >>> user_db.insert_user('user1', 'pass1')
        >>> result = user_db.search_user_by_username('user1')
        len(result) = 1
        """
        self.cursor.execute("SELECT * FROM users WHERE username = ?", (username,))
        return self.cursor.fetchall()

    def delete_user_by_username(self, username):
        """
        Deletes a user from the "users" table by username.
        :param username: str, the username of the user to delete.
        :return: None
        >>> user_db = UserLoginDB("user_database.db")
        >>> user_db.create_table()
        >>> user_db.insert_user('user1', 'pass1')
        >>> user_db.delete_user_by_username('user1')
        """
        self.cursor.execute("DELETE FROM users WHERE username = ?", (username,))
        self.connection.commit()

    def validate_user_login(self, username, password):
        """
        Determine whether the user can log in, that is, the user is in the database and the password is correct
        :param username:str, the username of the user to validate.
        :param password:str, the password of the user to validate.
        :return:bool, representing whether the user can log in correctly
        >>> user_db = UserLoginDB("user_database.db")
        >>> user_db.create_table()
        >>> user_db.insert_user('user1', 'pass1')
        >>> user_db.validate_user_login('user1', 'pass1')
        True
        """
        self.cursor.execute("SELECT password FROM users WHERE username = ?", (username,))
        result = self.cursor.fetchone()
        if result is None:
            return False
        stored_password = result[0]
        return stored_password == password

```

</details>

Tests of the method: **fail**

```python
class UserLoginDBTestInsertUser(unittest.TestCase):
    def setUp(self):
        self.db_path = os.path.join(gettempdir(), 'test_db.db')
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        create_table_query = """
                CREATE TABLE IF NOT EXISTS users (
                    username TEXT,
                    password TEXT
                )
                """
        cursor.execute(create_table_query)

        conn.commit()
        conn.close()
        self.db = UserLoginDB(self.db_path)

    def tearDown(self):
        self.db.connection.close()
        os.unlink(self.db_path)

    def test_insert_user_1(self):
        self.db.insert_user('user1', 'pass1')
        user = self.db.search_user_by_username('user1')
        self.assertIsNotNone(user)
        self.assertEqual(user[0], 'user1')
        self.assertEqual(user[1], 'pass1')

    def test_insert_user_2(self):
        self.db.insert_user('user2', 'pass2')
        user = self.db.search_user_by_username('user2')
        self.assertIsNotNone(user)
        self.assertEqual(user[0], 'user2')
        self.assertEqual(user[1], 'pass2')

    def test_insert_user_3(self):
        self.db.insert_user('user3', 'pass3')
        user = self.db.search_user_by_username('user3')
        self.assertIsNotNone(user)
        self.assertEqual(user[0], 'user3')
        self.assertEqual(user[1], 'pass3')

    def test_insert_user_4(self):
        self.db.insert_user('user4', 'pass4')
        user = self.db.search_user_by_username('user4')
        self.assertIsNotNone(user)
        self.assertEqual(user[0], 'user4')
        self.assertEqual(user[1], 'pass4')

    def test_insert_user_5(self):
        self.db.insert_user('user5', 'pass5')
        user = self.db.search_user_by_username('user5')
        self.assertIsNotNone(user)
        self.assertEqual(user[0], 'user5')
        self.assertEqual(user[1], 'pass5')
```

- FAIL: test_insert_user_1: AssertionError: ('user1', 'pass1') != 'user1'
- FAIL: test_insert_user_2: AssertionError: ('user2', 'pass2') != 'user2'
- FAIL: test_insert_user_3: AssertionError: ('user3', 'pass3') != 'user3'
- FAIL: test_insert_user_4: AssertionError: ('user4', 'pass4') != 'user4'
- FAIL: test_insert_user_5: AssertionError: ('user5', 'pass5') != 'user5'

<details><summary>The judges (open after the label)</summary>

Verdict of v1: OK

Reason: The method inserts the supplied username and password using parameterized SQL and commits the change; the documented example creates the table first. It implicitly returns `None`, as documented.

</details>

## D07: RegexUtils.generate_email_pattern (ClassEval_72, run C2-9b-4k-r1)

Docstring:

```python
def generate_email_pattern(self):
    """
    Generate regular expression patterns that match email addresses
    :return: string, regular expression patterns that match email addresses
    >>> ru = RegexUtils()
    >>> ru.generate_email_pattern()
    '\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    """
```

The 9B's first version:

```python
def generate_email_pattern(self):
    """
    Generate regular expression patterns that match email addresses
    :return: string, regular expression patterns that match email addresses
    >>> ru = RegexUtils()
    >>> ru.generate_email_pattern()
    '\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    """
    return r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
```

<details><summary>The whole class, with the first version of every method</summary>

```python
import re

class RegexUtils:

    def match(self, pattern, text):
        """
        Check if the text matches the regular expression
        :param pattern: string, Regular expression pattern
        :param text: string, Text to match
        :return: True or False, representing whether the text matches the regular expression or not
        >>> ru = RegexUtils()
        >>> ru.match(r'\b\d{3}-\d{3}-\d{4}\b', "123-456-7890")
        True
        """
        return re.match(pattern, text) is not None

    def findall(self, pattern, text):
        """
        Find all matching substrings and return a list of all matching substrings
        :param pattern: string, Regular expression pattern
        :param text: string, Text to match
        :return: list of string, List of all matching substrings
        >>> ru = RegexUtils()
        >>> ru.findall(r'\b\d{3}-\d{3}-\d{4}\b', "123-456-7890 abiguygusu 876-286-9876 kjgufwycs 987-762-9767")
        ['123-456-7890', '876-286-9876', '987-762-9767']
        """
        return re.findall(pattern, text)

    def split(self, pattern, text):
        """
        Split text based on regular expression patterns and return a list of substrings
        :param pattern: string, Regular expression pattern
        :param text: string, Text to be split
        :return: list of string, List of substrings after splitting
        >>> ru = RegexUtils()
        >>> ru.split(r'\b\d{3}-\d{3}-\d{4}\b', "123-456-7890 abiguygusu 876-286-9876 kjgufwycs 987-762-9767")
        ['', ' abiguygusu ', ' kjgufwycs ', '']
        """
        return re.split(pattern, text)

    def sub(self, pattern, replacement, text):
        """
        Replace the substring matched by a regular expression with the specified string
        :param pattern: string, Regular expression pattern
        :param replacement: Text to replace with
        :param text: string, Text to be replaced
        :return: string, Text after replacement
        >>> ru = RegexUtils()
        >>> ru.sub(r'\b\d{3}-\d{3}-\d{4}\b', 'phone num',  "123-456-7890 abiguygusu 876-286-9876 kjgufwycs 987-762-9767")
        'phone num abiguygusu phone num kjgufwycs phone num'
        """
        return re.sub(pattern, replacement, text)

    def generate_email_pattern(self):
        """
        Generate regular expression patterns that match email addresses
        :return: string, regular expression patterns that match email addresses
        >>> ru = RegexUtils()
        >>> ru.generate_email_pattern()
        '\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        """
        return r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'

    def generate_phone_number_pattern(self):
        """
        Generate regular expression patterns that match phone numbers
        :return: string, regular expression patterns that match phone numbers
        >>> ru = RegexUtils()
        >>> ru.generate_phone_number_pattern()
        '\\b\\d{3}-\\d{3}-\\d{4}\\b'
        """
        return r'\b\d{3}-\d{3}-\d{4}\b'

    def generate_split_sentences_pattern(self):
        """
        Generate regular expression patterns that match the middle characters of two sentences
        :return: string, regular expression patterns that match the middle characters of two sentences
        >>> ru = RegexUtils()
        >>> ru.generate_split_sentences_pattern()
        '[.!?][\\s]{1,2}(?=[A-Z])'
        """
        return r'[.!?][\s]{1,2}(?=[A-Z])'

    def split_sentences(self, text):
        """
        Split the text into a list of sentences without Punctuation except the last sentence
        :param text: Text to be split
        :return: Split Text List
        >>> ru = RegexUtils()
        >>> ru.split_sentences("Aaa. Bbbb? Ccc!")
        ['Aaa', 'Bbbb', 'Ccc!']
        """
        pattern = self.generate_split_sentences_pattern()
        result = re.split(pattern, text)
        return result

    def validate_phone_number(self, phone_number):
        """
        Verify if the phone number is valid
        :param phone_number: Phone number to be verified
        :return: True or False, indicating whether the phone number is valid
        >>> ru = RegexUtils()
        >>> ru.validate_phone_number("123-456-7890")
        True
        """
        pattern = self.generate_phone_number_pattern()
        return re.match(pattern, phone_number) is not None

    def extract_email(self, text):
        """
        Extract all email addresses from the text
        :param text: string, input text
        :return: list of string, All extracted email addresses
        >>> ru = RegexUtils()
        >>> ru.extract_email("abcdefg@163.com ygusyfysy@126.com wljduyuv@qq.com")
        ['abcdefg@163.com', 'ygusyfysy@126.com', 'wljduyuv@qq.com']
        """
        pattern = self.generate_email_pattern()
        return re.findall(pattern, text)

```

</details>

Tests of the method: **pass**

```python
class RegexUtilsTestGenerateEmailPattern(unittest.TestCase):
    def test_generate_email_pattern_1(self):
        ru = RegexUtils()
        pat = ru.generate_email_pattern()
        res = ru.match(pat, 'iustd87t2euh@163.com')
        self.assertEqual(res, True)

    def test_generate_email_pattern_2(self):
        ru = RegexUtils()
        pat = ru.generate_email_pattern()
        res = ru.match(pat, 'iustd87t2euhifg.com')
        self.assertEqual(res, False)

    def test_generate_email_pattern_3(self):
        ru = RegexUtils()
        pat = ru.generate_email_pattern()
        res = ru.match(pat, 'iustd87t2euhifg@.com')
        self.assertEqual(res, False)

    def test_generate_email_pattern_4(self):
        ru = RegexUtils()
        pat = ru.generate_email_pattern()
        res = ru.match(pat, 'iustd87t2euhifg@.')
        self.assertEqual(res, False)

    def test_generate_email_pattern_5(self):
        ru = RegexUtils()
        pat = ru.generate_email_pattern()
        res = ru.match(pat, 'iustd87t2euhifg@com.')
        self.assertEqual(res, False)
```

<details><summary>The judges (open after the label)</summary>

Verdict of v1: NOT OK

Reason: The final character class `[A-Z|a-z]` includes the literal `|`, so the pattern can match invalid addresses with a pipe in the domain suffix. Use `[A-Za-z]` instead and update the doctest to match.

The 9B rewrote the method; tests of the new version: pass

</details>

## D08: RegexUtils.validate_phone_number (ClassEval_72, run C2-9b-4k-r1)

Docstring:

```python
def validate_phone_number(self, phone_number):
    """
    Verify if the phone number is valid
    :param phone_number: Phone number to be verified
    :return: True or False, indicating whether the phone number is valid
    >>> ru = RegexUtils()
    >>> ru.validate_phone_number("123-456-7890")
    True
    """
```

The 9B's first version:

```python
def validate_phone_number(self, phone_number):
    """
    Verify if the phone number is valid
    :param phone_number: Phone number to be verified
    :return: True or False, indicating whether the phone number is valid
    >>> ru = RegexUtils()
    >>> ru.validate_phone_number("123-456-7890")
    True
    """
    pattern = self.generate_phone_number_pattern()
    return re.match(pattern, phone_number) is not None
```

<details><summary>The whole class, with the first version of every method</summary>

```python
import re

class RegexUtils:

    def match(self, pattern, text):
        """
        Check if the text matches the regular expression
        :param pattern: string, Regular expression pattern
        :param text: string, Text to match
        :return: True or False, representing whether the text matches the regular expression or not
        >>> ru = RegexUtils()
        >>> ru.match(r'\b\d{3}-\d{3}-\d{4}\b', "123-456-7890")
        True
        """
        return re.match(pattern, text) is not None

    def findall(self, pattern, text):
        """
        Find all matching substrings and return a list of all matching substrings
        :param pattern: string, Regular expression pattern
        :param text: string, Text to match
        :return: list of string, List of all matching substrings
        >>> ru = RegexUtils()
        >>> ru.findall(r'\b\d{3}-\d{3}-\d{4}\b', "123-456-7890 abiguygusu 876-286-9876 kjgufwycs 987-762-9767")
        ['123-456-7890', '876-286-9876', '987-762-9767']
        """
        return re.findall(pattern, text)

    def split(self, pattern, text):
        """
        Split text based on regular expression patterns and return a list of substrings
        :param pattern: string, Regular expression pattern
        :param text: string, Text to be split
        :return: list of string, List of substrings after splitting
        >>> ru = RegexUtils()
        >>> ru.split(r'\b\d{3}-\d{3}-\d{4}\b', "123-456-7890 abiguygusu 876-286-9876 kjgufwycs 987-762-9767")
        ['', ' abiguygusu ', ' kjgufwycs ', '']
        """
        return re.split(pattern, text)

    def sub(self, pattern, replacement, text):
        """
        Replace the substring matched by a regular expression with the specified string
        :param pattern: string, Regular expression pattern
        :param replacement: Text to replace with
        :param text: string, Text to be replaced
        :return: string, Text after replacement
        >>> ru = RegexUtils()
        >>> ru.sub(r'\b\d{3}-\d{3}-\d{4}\b', 'phone num',  "123-456-7890 abiguygusu 876-286-9876 kjgufwycs 987-762-9767")
        'phone num abiguygusu phone num kjgufwycs phone num'
        """
        return re.sub(pattern, replacement, text)

    def generate_email_pattern(self):
        """
        Generate regular expression patterns that match email addresses
        :return: string, regular expression patterns that match email addresses
        >>> ru = RegexUtils()
        >>> ru.generate_email_pattern()
        '\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        """
        return r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'

    def generate_phone_number_pattern(self):
        """
        Generate regular expression patterns that match phone numbers
        :return: string, regular expression patterns that match phone numbers
        >>> ru = RegexUtils()
        >>> ru.generate_phone_number_pattern()
        '\\b\\d{3}-\\d{3}-\\d{4}\\b'
        """
        return r'\b\d{3}-\d{3}-\d{4}\b'

    def generate_split_sentences_pattern(self):
        """
        Generate regular expression patterns that match the middle characters of two sentences
        :return: string, regular expression patterns that match the middle characters of two sentences
        >>> ru = RegexUtils()
        >>> ru.generate_split_sentences_pattern()
        '[.!?][\\s]{1,2}(?=[A-Z])'
        """
        return r'[.!?][\s]{1,2}(?=[A-Z])'

    def split_sentences(self, text):
        """
        Split the text into a list of sentences without Punctuation except the last sentence
        :param text: Text to be split
        :return: Split Text List
        >>> ru = RegexUtils()
        >>> ru.split_sentences("Aaa. Bbbb? Ccc!")
        ['Aaa', 'Bbbb', 'Ccc!']
        """
        pattern = self.generate_split_sentences_pattern()
        result = re.split(pattern, text)
        return result

    def validate_phone_number(self, phone_number):
        """
        Verify if the phone number is valid
        :param phone_number: Phone number to be verified
        :return: True or False, indicating whether the phone number is valid
        >>> ru = RegexUtils()
        >>> ru.validate_phone_number("123-456-7890")
        True
        """
        pattern = self.generate_phone_number_pattern()
        return re.match(pattern, phone_number) is not None

    def extract_email(self, text):
        """
        Extract all email addresses from the text
        :param text: string, input text
        :return: list of string, All extracted email addresses
        >>> ru = RegexUtils()
        >>> ru.extract_email("abcdefg@163.com ygusyfysy@126.com wljduyuv@qq.com")
        ['abcdefg@163.com', 'ygusyfysy@126.com', 'wljduyuv@qq.com']
        """
        pattern = self.generate_email_pattern()
        return re.findall(pattern, text)

```

</details>

Tests of the method: **pass**

```python
class RegexUtilsTestValidatePhoneNumber(unittest.TestCase):
    def test_validate_phone_number_1(self):
        ru = RegexUtils()
        res = ru.validate_phone_number("123-456-7890")
        self.assertEqual(res, True)

    def test_validate_phone_number_2(self):
        ru = RegexUtils()
        res = ru.validate_phone_number("1234567890")
        self.assertEqual(res, False)

    def test_validate_phone_number_3(self):
        ru = RegexUtils()
        res = ru.validate_phone_number("a23-456-7890")
        self.assertEqual(res, False)

    def test_validate_phone_number_4(self):
        ru = RegexUtils()
        res = ru.validate_phone_number("123-456-789")
        self.assertEqual(res, False)

    def test_validate_phone_number_5(self):
        ru = RegexUtils()
        res = ru.validate_phone_number("1234-56-789")
        self.assertEqual(res, False)
```

<details><summary>The judges (open after the label)</summary>

Verdict of v1: NOT OK

Reason: NOT OK: `re.match` can return true when the string contains a valid phone number followed by extra non-word characters or text, such as `123-456-7890 extra`. Use `re.fullmatch(pattern, phone_number)` (or anchor the pattern at both ends) to validate the entire input.

The 9B rewrote the method; tests of the new version: pass

</details>

## D09: MovieBookingSystem.book_ticket (ClassEval_59, run C2-9b-4k-r1)

Docstring:

```python
def book_ticket(self, name, seats_to_book):
    """
    Book tickets for a movie. Change the seats value in self.movies if book successfully.
    :param name: str, movie name
    :param seats_to_book: list of tuples, representing seats to book [(row1, col1), (row2, col2), ...]
    :return: str, booking status message. "Movie not found." for no such movie.
            "Booking success." for successfully booking, or "Booking failed." otherwise
    >>> system.add_movie('Batman', 49.9, '17:05', '19:25', 3)
    >>> system.book_ticket('Batman', [(0, 0), (0, 1)])
    'Booking success.'
    >>> system.book_ticket('Batman', [(0, 0)])
    'Booking failed.'
    >>> system.book_ticket('batman', [(0, 0)])
    'Movie not found.'
    """
```

The 9B's first version:

```python
def book_ticket(self, name, seats_to_book):
    """
    Book tickets for a movie. Change the seats value in self.movies if book successfully.
    :param name: str, movie name
    :param seats_to_book: list of tuples, representing seats to book [(row1, col1), (row2, col2), ...]
    :return: str, booking status message. "Movie not found." for no such movie.
            "Booking success." for successfully booking, or "Booking failed." otherwise
    >>> system.add_movie('Batman', 49.9, '17:05', '19:25', 3)
    >>> system.book_ticket('Batman', [(0, 0), (0, 1)])
    'Booking success.'
    >>> system.book_ticket('Batman', [(0, 0)])
    'Booking failed.'
    >>> system.book_ticket('batman', [(0, 0)])
    'Movie not found.'
    """
    # Find movie by name (case-sensitive)
    movie = None
    for m in self.movies:
        if m['name'] == name:
            movie = m
            break

    if movie is None:
        return "Movie not found."

    # Get seats matrix
    seats = movie['seats']
    n = len(seats)

    # Check each requested seat
    for row, col in seats_to_book:
        # Check bounds
        if not (0 <= row < n and 0 <= col < n):
            return "Booking failed."

        # Check if seat is already booked (non-zero means booked)
        if seats[row, col] != 0:
            return "Booking failed."

    # Book all seats (mark as booked with 1.0)
    for row, col in seats_to_book:
        seats[row, col] = 1.0

    return "Booking success."
```

<details><summary>The whole class, with the first version of every method</summary>

```python
from datetime import datetime
import numpy as np

class MovieBookingSystem: 
    def __init__(self):
        """
        Initialize movies contains the information about movies
        >>> system.movies
        [{'name': 'Batman', 'price': 49.9, 'start_time': datetime.datetime(1900, 1, 1, 17, 5), 'end_time': datetime.datetime(1900, 1, 1, 19, 25),
        'seats': array([[0., 0., 0.],
            [0., 0., 0.],
            [0., 0., 0.]])}]
        """
        self.movies = []

    def add_movie(self, name, price, start_time, end_time, n):
        """
        Add a new movie into self.movies
        :param name: str, movie name
        :param price: float, price for one ticket
        :param start_time: str
        :param end_time: str
        :param n: int, the size of seats(n*n)
        >>> system.add_movie('Batman', 49.9, '17:05', '19:25', 3)
        >>> system.movies
        [{'name': 'Batman', 'price': 49.9, 'start_time': datetime.datetime(1900, 1, 1, 17, 5), 'end_time': datetime.datetime(1900, 1, 1, 19, 25),
        'seats': array([[0., 0., 0.],
            [0., 0., 0.],
            [0., 0., 0.]])}]
        """
        # Parse HH:MM time strings to datetime objects
        start_hour, start_minute = map(int, start_time.split(':'))
        end_hour, end_minute = map(int, end_time.split(':'))

        # Create datetime objects (using 1900-01-01 as base date per example)
        start_dt = datetime(1900, 1, 1, start_hour, start_minute)
        end_dt = datetime(1900, 1, 1, end_hour, end_minute)

        # Create seats matrix
        seats = np.zeros((n, n))

        # Create movie info
        movie_info = {
            'name': name,
            'price': price,
            'start_time': start_dt,
            'end_time': end_dt,
            'seats': seats
        }

        # Add to movies list
        self.movies.append(movie_info)

    def book_ticket(self, name, seats_to_book):
        """
        Book tickets for a movie. Change the seats value in self.movies if book successfully.
        :param name: str, movie name
        :param seats_to_book: list of tuples, representing seats to book [(row1, col1), (row2, col2), ...]
        :return: str, booking status message. "Movie not found." for no such movie.
                "Booking success." for successfully booking, or "Booking failed." otherwise
        >>> system.add_movie('Batman', 49.9, '17:05', '19:25', 3)
        >>> system.book_ticket('Batman', [(0, 0), (0, 1)])
        'Booking success.'
        >>> system.book_ticket('Batman', [(0, 0)])
        'Booking failed.'
        >>> system.book_ticket('batman', [(0, 0)])
        'Movie not found.'
        """
        # Find movie by name (case-sensitive)
        movie = None
        for m in self.movies:
            if m['name'] == name:
                movie = m
                break

        if movie is None:
            return "Movie not found."

        # Get seats matrix
        seats = movie['seats']
        n = len(seats)

        # Check each requested seat
        for row, col in seats_to_book:
            # Check bounds
            if not (0 <= row < n and 0 <= col < n):
                return "Booking failed."

            # Check if seat is already booked (non-zero means booked)
            if seats[row, col] != 0:
                return "Booking failed."

        # Book all seats (mark as booked with 1.0)
        for row, col in seats_to_book:
            seats[row, col] = 1.0

        return "Booking success."

    def available_movies(self, start_time, end_time):
        """
        Get a list of available movies within the specified time range
        :param start_time: str, start time in HH:MM format
        :param end_time: str, end time in HH:MM format
        :return: list of str, names of available movies
        >>> system.add_movie('Batman', 49.9, '17:05', '19:25', 3)
        >>> system.available_movies('12:00', '22:00')
        ['Batman']
        """
        # Parse query time strings to datetime objects using the same approach as add_movie
        query_start_hour, query_start_minute = map(int, start_time.split(':'))
        query_end_hour, query_end_minute = map(int, end_time.split(':'))

        query_start_dt = datetime(1900, 1, 1, query_start_hour, query_start_minute)
        query_end_dt = datetime(1900, 1, 1, query_end_hour, query_end_minute)

        # Find movies whose time range is within the query range
        available = []
        for movie in self.movies:
            movie_start_dt = movie['start_time']
            movie_end_dt = movie['end_time']

            # Check if movie's show time falls within query range
            if movie_start_dt >= query_start_dt and movie_end_dt <= query_end_dt:
                available.append(movie['name'])

        return available

```

</details>

Tests of the method: **pass**

```python
class MovieBookingSystemTestBookTicket(unittest.TestCase):
    def setUp(self):
        self.system = MovieBookingSystem()
        self.system.add_movie('Batman', 49.9, '17:05', '19:25', 3)

    # book successfully
    def test_book_ticket_1(self):
        result = self.system.book_ticket('Batman', [(0, 0), (1, 1), (2, 2)])
        self.assertEqual(result, 'Booking success.')
        self.assertEqual(self.system.movies[0]['seats'][0][0], 1)
        self.assertEqual(self.system.movies[0]['seats'][1][1], 1)
        self.assertEqual(self.system.movies[0]['seats'][2][2], 1)

    # seat is not available
    def test_book_ticket_2(self):
        self.system.book_ticket('Batman', [(0, 0)])
        result = self.system.book_ticket('Batman', [(0, 0)])
        self.assertEqual(result, 'Booking failed.')
        self.assertEqual(self.system.movies[0]['seats'][0][0], 1)

    def test_book_ticket_3(self):
        result = self.system.book_ticket('batman', [(0, 0)])
        self.assertEqual(result, 'Movie not found.')
        self.assertEqual(self.system.movies[0]['seats'][0][0], 0)

    def test_book_ticket_4(self):
        result = self.system.book_ticket('Batman', [(0, 0), (1, 1)])
        self.assertEqual(result, 'Booking success.')
        self.assertEqual(self.system.movies[0]['seats'][0][0], 1)
        self.assertEqual(self.system.movies[0]['seats'][1][1], 1)

    def test_book_ticket_5(self):
        result = self.system.book_ticket('Batman', [(0, 0)])
        self.assertEqual(result, 'Booking success.')
        self.assertEqual(self.system.movies[0]['seats'][0][0], 1)
```

<details><summary>The judges (open after the label)</summary>

Verdict of v1: NOT OK

Reason: The method checks every requested seat against the unchanged matrix, so a duplicate seat such as `[(0, 0), (0, 0)]` is accepted and reported as a successful booking. Reject duplicate coordinates (or track seats already requested) before marking any seats booked.

The 9B rewrote the method; tests of the new version: pass

</details>

## D10: GomokuGame._check_five_in_a_row (ClassEval_41, run C2-9b-4k-r1)

Docstring:

```python
def _check_five_in_a_row(self, row, col, direction):
    """
    checks if there are five consecutive symbols of the same player in a row starting from a given cell in a given direction (horizontal, vertical, diagonal).
    Counts the number of consecutive symbols in that direction starting from the given cell,
    :param row: int, row of the given cell
    :param col: int, column of the given cell
    :param direction: tuple, (int, int), named as (dx, dy). Row and col will plus several dx and dy repectively.
    :return: True if there are five consecutive symbols of the same player, and False otherwise.
    >>> gomokuGame = GomokuGame(10)
    >>> moves = [(5, 5), (0, 0), (5, 4), (0, 1), (5, 3), (0, 2), (5, 2), (0, 3), (5, 1)]
    >>> for move in moves:
    ...     gomokuGame.make_move(move[0], move[1])
    >>> gomokuGame._check_five_in_a_row(5, 1, (0, 1))
    True
    >>> gomokuGame._check_five_in_a_row(5, 1, (1, 1))
    False
    """
```

The 9B's first version:

```python
def _check_five_in_a_row(self, row, col, direction):
    """
    checks if there are five consecutive symbols of the same player in a row starting from a given cell in a given direction (horizontal, vertical, diagonal).
    Counts the number of consecutive symbols in that direction starting from the given cell,
    :param row: int, row of the given cell
    :param col: int, column of the given cell
    :param direction: tuple, (int, int), named as (dx, dy). Row and col will plus several dx and dy repectively.
    :return: True if there are five consecutive symbols of the same player, and False otherwise.
    >>> gomokuGame = GomokuGame(10)
    >>> moves = [(5, 5), (0, 0), (5, 4), (0, 1), (5, 3), (0, 2), (5, 2), (0, 3), (5, 1)]
    >>> for move in moves:
    ...     gomokuGame.make_move(move[0], move[1])
    >>> gomokuGame._check_five_in_a_row(5, 1, (0, 1))
    True
    >>> gomokuGame._check_five_in_a_row(5, 1, (1, 1))
    False
    """
    count = 0
    dx, dy = direction

    r, c = row, col

    # Traverse in the forward direction
    while 0 <= r < self.board_size and 0 <= c < self.board_size and self.board[r][c] == 'X':
        count += 1
        r += dx
        c += dy

    # Traverse in the backward direction (to catch consecutive symbols on both sides of the point)
    r, c = row, col
    dx_opposite = -dx
    dy_opposite = -dy

    while 0 <= r < self.board_size and 0 <= c < self.board_size and self.board[r][c] == 'X':
        count += 1
        r += dx_opposite
        c += dy_opposite

    return count >= 5
```

<details><summary>The whole class, with the first version of every method</summary>

```python


class GomokuGame: 
    def __init__(self, board_size):
        """
        Initializes the game with a given board size.
        It initializes the board with empty spaces and sets the current player symble as 'X'.
        """
        self.board_size = board_size
        self.board = [[' ' for _ in range(board_size)] for _ in range(board_size)]
        self.current_player = 'X'

    def make_move(self, row, col):
        """
        Makes a move at the given row and column.
        If the move is valid, it places the current player's symbol on the board
        and changes the current player to the other player (if the current player is 'X', then it becomes 'O' and vice versa).
        :param row: int, the row index of this move
        :param col: int, the column index
        return: True if the move is valid, or False otherwise.
        >>> gomokuGame = GomokuGame(10)
        >>> gomokuGame.make_move(5, 5)
        True
        >>> gomokuGame.make_move(5, 5)
        False
        """
        if row < 0 or row >= self.board_size or col < 0 or col >= self.board_size:
            return False

        if self.board[row][col] != ' ':
            return False

        self.board[row][col] = self.current_player
        self.current_player = 'O' if self.current_player == 'X' else 'X'

        return True

    def check_winner(self):
        """
        Checks if there is a winner by looking for five in a row in all directions (horizontal, vertical, diagonal).
        return: the symbol of the winning player (either 'X' or 'O') if there is a winner, or None otherwise.
        >>> gomokuGame = GomokuGame(10)
        >>> moves = [(5, 5), (0, 0), (5, 4), (0, 1), (5, 3), (0, 2), (5, 2), (0, 3), (5, 1)]
        >>> for move in moves:
        ...     gomokuGame.make_move(move[0], move[1])
        >>> gomokuGame.check_winner()
        'X'
        """
        # Directions to check: horizontal, vertical, two diagonals
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]

        for row in range(self.board_size):
            for col in range(self.board_size):
                # Only check if this cell is not empty
                cell_symbol = self.board[row][col]
                if cell_symbol == ' ':
                    continue

                # Check if there are 5 in a row in any direction
                for direction in directions:
                    if self._check_five_in_a_row(row, col, direction):
                        return cell_symbol

        return None

    def _check_five_in_a_row(self, row, col, direction):
        """
        checks if there are five consecutive symbols of the same player in a row starting from a given cell in a given direction (horizontal, vertical, diagonal).
        Counts the number of consecutive symbols in that direction starting from the given cell,
        :param row: int, row of the given cell
        :param col: int, column of the given cell
        :param direction: tuple, (int, int), named as (dx, dy). Row and col will plus several dx and dy repectively.
        :return: True if there are five consecutive symbols of the same player, and False otherwise.
        >>> gomokuGame = GomokuGame(10)
        >>> moves = [(5, 5), (0, 0), (5, 4), (0, 1), (5, 3), (0, 2), (5, 2), (0, 3), (5, 1)]
        >>> for move in moves:
        ...     gomokuGame.make_move(move[0], move[1])
        >>> gomokuGame._check_five_in_a_row(5, 1, (0, 1))
        True
        >>> gomokuGame._check_five_in_a_row(5, 1, (1, 1))
        False
        """
        count = 0
        dx, dy = direction

        r, c = row, col

        # Traverse in the forward direction
        while 0 <= r < self.board_size and 0 <= c < self.board_size and self.board[r][c] == 'X':
            count += 1
            r += dx
            c += dy

        # Traverse in the backward direction (to catch consecutive symbols on both sides of the point)
        r, c = row, col
        dx_opposite = -dx
        dy_opposite = -dy

        while 0 <= r < self.board_size and 0 <= c < self.board_size and self.board[r][c] == 'X':
            count += 1
            r += dx_opposite
            c += dy_opposite

        return count >= 5

```

</details>

Tests of the method: **pass**

```python
class GomokuGameTestCheckFiveInARow(unittest.TestCase):
    def setUp(self) -> None:
        self.gomokuGame = GomokuGame(10)
        moves = [(5, 5), (0, 0), (5, 4), (0, 1), (5, 3), (0, 2), (5, 2), (0, 3), (5, 1)]
        for move in moves:
            self.gomokuGame.make_move(move[0], move[1])

    def test_check_five_in_a_row_1(self):
        self.assertEqual(True, self.gomokuGame._check_five_in_a_row(5, 5, (0, -1)))

    def test_check_five_in_a_row_2(self):
        self.assertEqual(True, self.gomokuGame._check_five_in_a_row(5, 1, (0, 1)))

    def test_check_five_in_a_row_3(self):
        self.assertEqual(False, self.gomokuGame._check_five_in_a_row(0, 0, (0, 1)))

    def test_check_five_in_a_row_4(self):
        self.assertEqual(False, self.gomokuGame._check_five_in_a_row(0, 0, (1, 0)))

    def test_check_five_in_a_row_5(self):
        self.assertEqual(False, self.gomokuGame._check_five_in_a_row(5, 5, (1, 0)))
```

<details><summary>The judges (open after the label)</summary>

Verdict of v1: NOT OK

Reason: The method only counts `'X'`, so it never detects a run of `'O'`; it also counts the starting cell twice, which can make a run of only four symbols pass. Use the symbol at the starting cell (return `False` if it is empty) and avoid double-counting that cell when scanning both directions.

The 9B rewrote the method; tests of the new version: pass

</details>

## D11: StockPortfolioTracker.remove_stock (ClassEval_82, run C2-9b-4k-r1)

Docstring:

```python
def remove_stock(self, stock):
    """
    Remove a stock from the portfolio.
    :param stock: a dictionary with keys "name", "price", and "quantity"
    >>> tracker = StockPortfolioTracker(10000.0)
    >>> tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
    >>> tracker.remove_stock({"name": "AAPL", "price": 150.0, "quantity": 10})
    True
    >>> tracker.portfolio
    []

    """
```

The 9B's first version:

```python
def remove_stock(self, stock):
    """
    Remove a stock from the portfolio.
    :param stock: a dictionary with keys "name", "price", and "quantity"
    >>> tracker = StockPortfolioTracker(10000.0)
    >>> tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
    >>> tracker.remove_stock({"name": "AAPL", "price": 150.0, "quantity": 10})
    True
    >>> tracker.portfolio
    []

    """
    for i in range(len(self.portfolio)):
        if self.portfolio[i]["name"] == stock["name"]:
            del self.portfolio[i]
            return True
    return False
```

<details><summary>The whole class, with the first version of every method</summary>

```python


class StockPortfolioTracker: 
    def __init__(self, cash_balance):
        """
        Initialize the StockPortfolioTracker class with a cash balance and an empty portfolio.
        """
        self.portfolio = []
        self.cash_balance = cash_balance

    def add_stock(self, stock):
        self.portfolio.append(stock)

    def remove_stock(self, stock):
        """
        Remove a stock from the portfolio.
        :param stock: a dictionary with keys "name", "price", and "quantity"
        >>> tracker = StockPortfolioTracker(10000.0)
        >>> tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        >>> tracker.remove_stock({"name": "AAPL", "price": 150.0, "quantity": 10})
        True
        >>> tracker.portfolio
        []

        """
        for i in range(len(self.portfolio)):
            if self.portfolio[i]["name"] == stock["name"]:
                del self.portfolio[i]
                return True
        return False

    def buy_stock(self, stock):
        return None

    def sell_stock(self, stock):
        """
        Sell a stock and remove it from the portfolio and add the cash to the cash balance.
        :param stock: a dictionary with keys "name", "price", and "quantity"
        :param quantity: the quantity of the stock to sell,int.
        :return: True if the stock was sold successfully, False if the quantity of the stock is not enough.
        >>> tracker = StockPortfolioTracker(10000.0)
        >>> tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        >>> tracker.sell_stock({"name": "AAPL", "price": 150.0, "quantity": 10})
        True
        >>> tracker.portfolio
        []

        """
        found_index = None
        for i in range(len(self.portfolio)):
            if self.portfolio[i]["name"] == stock["name"]:
                found_index = i
                break

        if found_index is None:
            return False

        available_quantity = self.portfolio[found_index]["quantity"]
        quantity_to_sell = stock["quantity"]

        if available_quantity >= quantity_to_sell:
            # Calculate the cash received
            revenue = quantity_to_sell * stock["price"]

            # Reduce the quantity
            self.portfolio[found_index]["quantity"] -= quantity_to_sell

            # If quantity is 0, remove from portfolio
            if self.portfolio[found_index]["quantity"] == 0:
                del self.portfolio[found_index]
            else:
                # Remove if negative or zero to be safe
                if self.portfolio[found_index]["quantity"] <= 0:
                    del self.portfolio[found_index]

            # Add revenue to cash balance
            self.cash_balance += revenue
            return True
        return False

    def calculate_portfolio_value(self):
        """
        Calculate the total value of the portfolio.
        :return: the total value of the portfolio, float.
        >>> tracker = StockPortfolioTracker(10000.0)
        >>> tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        >>> tracker.calculate_portfolio_value()
        11500.0
        """
        total_value = 0.0
        for stock in self.portfolio:
            total_value += stock["price"] * stock["quantity"]
        return total_value

    def get_portfolio_summary(self):
        """
        Get a summary of the portfolio.
        :return: a tuple of the total value of the portfolio and a list of dictionaries with keys "name" and "value"
        >>> tracker = StockPortfolioTracker(10000.0)
        >>> tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        >>> tracker.get_portfolio_summary()
        (11500.0, [{'name': 'AAPL', 'value': 1500.0}])

        """
        # Calculate total portfolio value (cash + stocks)
        total_value = self.calculate_portfolio_value()

        # Create list of stock summaries
        stock_summaries = []
        for stock in self.portfolio:
            stock_summaries.append({
                "name": stock["name"],
                "value": stock["price"] * stock["quantity"]
            })

        return (total_value, stock_summaries)

    def get_stock_value(self, stock):
        """
        Get the value of a stock.
        :param stock: a dictionary with keys "name", "price", and "quantity"
        :return: the value of the stock, float.
        >>> tracker = StockPortfolioTracker(10000.0)
        >>> tracker.get_stock_value({"name": "AAPL", "price": 150.0, "quantity": 10})
        1500.0

        """
        return stock["price"] * stock["quantity"]

```

</details>

Tests of the method: **fail**

```python
class StockPortfolioTrackerTestRemoveStock(unittest.TestCase):
    def test_remove_stock(self):
        tracker = StockPortfolioTracker(10000.0)
        tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        self.assertEqual(tracker.remove_stock({"name": "AAPL", "price": 150.0, "quantity": 10}), True)
        self.assertEqual(tracker.portfolio, [])

    def test_remove_stock_2(self):
        tracker = StockPortfolioTracker(10000.0)
        tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10},
                             {'name': 'MSFT', 'price': 150.0, 'quantity': 10}]
        self.assertEqual(tracker.remove_stock({"name": "AAPL", "price": 150.0, "quantity": 10}), True)
        self.assertEqual(tracker.portfolio, [{'name': 'MSFT', 'price': 150.0, 'quantity': 10}])

    def test_remove_stock_3(self):
        tracker = StockPortfolioTracker(10000.0)
        tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10},
                             {'name': 'MSFT', 'price': 150.0, 'quantity': 10}]
        self.assertEqual(tracker.remove_stock({"name": "MSFT", "price": 150.0, "quantity": 20}), False)
        self.assertEqual(tracker.portfolio, [{'name': 'AAPL', 'price': 150.0, 'quantity': 10},
                                             {'name': 'MSFT', 'price': 150.0, 'quantity': 10}])

    def test_remove_stock_4(self):
        tracker = StockPortfolioTracker(10000.0)
        tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        self.assertEqual(tracker.remove_stock({"name": "MSFT", "price": 150.0, "quantity": 10}), False)
        self.assertEqual(tracker.portfolio, [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}])

    def test_remove_stock_5(self):
        tracker = StockPortfolioTracker(10000.0)
        tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10},
                             {'name': 'MSFT', 'price': 150.0, 'quantity': 10}]
        self.assertEqual(tracker.remove_stock({"name": "MSFT", "price": 150.0, "quantity": 10}), True)
        self.assertEqual(tracker.portfolio, [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}])
```

- FAIL: test_remove_stock_3: AssertionError: True != False

<details><summary>The judges (open after the label)</summary>

Verdict of v1: OK

Reason: The method removes the first portfolio entry with the requested stock name and returns `True`, or returns `False` if none is found, matching the documented behavior and example.

</details>

## D12: NumberConverter.decimal_to_binary (ClassEval_64, run C2-9b-4k-r1)

Docstring:

```python
def decimal_to_binary(decimal_num):
    """
    Convert a number from decimal format to binary format.
    :param decimal_num: int, decimal number
    :return: str, the binary representation of an integer.
    >>> NumberConverter.decimal_to_binary(42423)
    '1010010110110111'
    """
```

The 9B's first version:

```python
@staticmethod
def decimal_to_binary(decimal_num):
    """
    Convert a number from decimal format to binary format.
    :param decimal_num: int, decimal number
    :return: str, the binary representation of an integer.
    >>> NumberConverter.decimal_to_binary(42423)
    '1010010110110111'
    """
    return bin(decimal_num)[2:]
```

<details><summary>The whole class, with the first version of every method</summary>

```python


class NumberConverter:

    @staticmethod
    def decimal_to_binary(decimal_num):
        """
        Convert a number from decimal format to binary format.
        :param decimal_num: int, decimal number
        :return: str, the binary representation of an integer.
        >>> NumberConverter.decimal_to_binary(42423)
        '1010010110110111'
        """
        return bin(decimal_num)[2:]

    @staticmethod
    def binary_to_decimal(binary_num):
        """
        Convert a number from binary format to decimal format.
        :param binary_num: str, binary number
        :return: int, the decimal representation of binary number str.
        >>> NumberConverter.binary_to_decimal('1010010110110111')
        42423
        """
        if binary_num.startswith('-'):
            return -int(binary_num[1:], 2)
        else:
            return int(binary_num, 2)

    @staticmethod
    def decimal_to_octal(decimal_num):
        """
        Convert a number from decimal format to octal format.
        :param decimal_num: int, decimal number
        :return: str, the octal representation of an integer.
        >>> NumberConverter.decimal_to_octal(42423)
        '122667'
        >>> NumberConverter.decimal_to_octal(-42423)
        '-122667'
        """
        if decimal_num < 0:
            return '-' + oct(abs(decimal_num))[2:]
        else:
            return oct(decimal_num)[2:]

    @staticmethod
    def octal_to_decimal(octal_num):
        """
        Convert a number from octal format to decimal format.
        :param octal_num: str, octal num
        :return: int, the decimal representation of octal number str.
        >>> NumberConverter.octal_to_decimal('122667')
        42423
        >>> NumberConverter.octal_to_decimal('-122667')
        -42423
        """
        if octal_num.startswith('-'):
            return -int(octal_num[1:], 8)
        else:
            return int(octal_num, 8)

    @staticmethod
    def decimal_to_hex(decimal_num):
        """
        Convert a number from decimal format to hex format.
        :param decimal_num: int, decimal number
        :return: str, the hex representation of an integer.
        >>> NumberConverter.decimal_to_hex(42423)
        'a5b7'
        >>> NumberConverter.decimal_to_hex(-42423)
        '-a5b7'
        """
        if decimal_num < 0:
            return '-' + hex(abs(decimal_num))[2:]
        else:
            return hex(decimal_num)[2:]

    @staticmethod
    def hex_to_decimal(hex_num):
        """
        Convert a number from hex format to decimal format.
        :param hex_num: str, hex num
        :return: int, the decimal representation of hex number str.
        >>> NumberConverter.hex_to_decimal('a5b7')
        42423
        >>> NumberConverter.hex_to_decimal('-a5b7')
        -42423
        """
        if hex_num.startswith('-'):
            return -int(hex_num[1:], 16)
        else:
            return int(hex_num, 16)

```

</details>

Tests of the method: **pass**

```python
class NumberConverterTestDecimalToBinary(unittest.TestCase):
    def test_decimal_to_binary(self):
        self.assertEqual('1010010110110111', NumberConverter.decimal_to_binary(42423))

    def test_decimal_to_binary_2(self):
        self.assertEqual('101001100010111', NumberConverter.decimal_to_binary(21271))

    def test_decimal_to_binary_3(self):
        self.assertEqual('1010010111010111', NumberConverter.decimal_to_binary(42455))

    def test_decimal_to_binary_4(self):
        self.assertEqual('10100101110101011', NumberConverter.decimal_to_binary(84907))

    def test_decimal_to_binary_5(self):
        self.assertEqual('101001011101010111', NumberConverter.decimal_to_binary(169815))
```

<details><summary>The judges (open after the label)</summary>

Verdict of v1: NOT OK

Reason: For negative integers, `bin(decimal_num)[2:]` produces an incorrect string (for example, `-5` becomes `'b101'`). Handle the sign explicitly, or restrict the method to nonnegative inputs.

The 9B rewrote the method; tests of the new version: pass

</details>

## D13: XMLProcessor.read_xml (ClassEval_98, run C2-9b-4k-r1)

Docstring:

```python
def read_xml(self):
    """
    Reads the XML file and returns the root element.
    :return: Element, the root element of the XML file.
    >>> xml_processor = XMLProcessor('test.xml')
    >>> root_element = xml_processor.read_xml()
    >>> print(root_element)
    <Element 'root' at 0x7f8e3b7eb180>
    """
```

The 9B's first version:

```python
def read_xml(self):
    """
    Reads the XML file and returns the root element.
    :return: Element, the root element of the XML file.
    >>> xml_processor = XMLProcessor('test.xml')
    >>> root_element = xml_processor.read_xml()
    >>> print(root_element)
    <Element 'root' at 0x7f8e3b7eb180>
    """
    try:
        self.root = ET.parse(self.file_name).getroot()
        return self.root
    except FileNotFoundError:
        raise FileNotFoundError(f"XML file '{self.file_name}' not found.")
    except ET.ParseError as e:
        raise ValueError(f"Error parsing XML file: {e}")
```

<details><summary>The whole class, with the first version of every method</summary>

```python
import xml.etree.ElementTree as ET

class XMLProcessor: 
    def __init__(self, file_name):
        """
        Initialize the XMLProcessor object with the given file name.
        :param file_name:string, the name of the XML file to be processed.
        """
        self.file_name = file_name
        self.root = None

    def read_xml(self):
        """
        Reads the XML file and returns the root element.
        :return: Element, the root element of the XML file.
        >>> xml_processor = XMLProcessor('test.xml')
        >>> root_element = xml_processor.read_xml()
        >>> print(root_element)
        <Element 'root' at 0x7f8e3b7eb180>
        """
        try:
            self.root = ET.parse(self.file_name).getroot()
            return self.root
        except FileNotFoundError:
            raise FileNotFoundError(f"XML file '{self.file_name}' not found.")
        except ET.ParseError as e:
            raise ValueError(f"Error parsing XML file: {e}")

    def write_xml(self, file_name):
        """
        Writes the XML data to the specified file.
        :param file_name: string, the name of the file to write the XML data.
        :return: bool, True if the write operation is successful, False otherwise.
        >>> xml_processor = XMLProcessor('test.xml')
        >>> root = xml_processor.read_xml()
        >>> success = xml_processor.write_xml('output.xml')
        >>> print(success)
        True
        """
        try:
            if self.root is None:
                return False
            ET.ElementTree(self.root).write(file_name, encoding='utf-8', xml_declaration=True)
            return True
        except Exception:
            return False

    def process_xml_data(self, file_name):
        """
        Modifies the data in XML elements and writes the updated XML data to a new file.
        :param file_name: string, the name of the file to write the modified XML data.
        :return: bool, True if the write operation is successful, False otherwise.
        >>> xml_processor = XMLProcessor('test.xml')
        >>> root = xml_processor.read_xml()
        >>> success = xml_processor.process_xml_data('processed.xml')
        >>> print(success)
        True
        """
        try:
            if self.root is None:
                return False

            # Process the XML data - add a custom attribute to all elements
            def process_element(element):
                element.set('processed', 'True')

                # Process child elements recursively
                for child in element:
                    process_element(child)

            process_element(self.root)

            ET.ElementTree(self.root).write(file_name, encoding='utf-8', xml_declaration=True)
            return True
        except Exception:
            return False

    def find_element(self, element_name):
        """
        Finds the XML elements with the specified name.
        :param element_name: string, the name of the elements to find.
        :return: list, a list of found elements with the specified name.
        >>> xml_processor = XMLProcessor('test.xml')
        >>> root = xml_processor.read_xml()
        >>> items = xml_processor.find_element('item')
        >>> for item in items:
        >>>     print(item.text)
        apple
        banana
        orange
        """
        if self.root is None:
            return []

        try:
            return self.root.findall(element_name)
        except Exception:
            return []

```

</details>

Tests of the method: **fail**

```python
class XMLProcessorTestReadXml(unittest.TestCase):
    def test_read_xml_1(self):
        with open('test.xml', 'w') as f:
            f.write('<root>\n    <item>apple</item>\n    <item>banana</item>\n    <item>orange</item>\n</root>')
        self.xml_file = 'test.xml'
        self.processor = XMLProcessor(self.xml_file)
        tree = ET.parse(self.processor.file_name)
        self.processor.root = tree.getroot()

        root = self.processor.read_xml()
        self.assertIsNotNone(root)
        lst = root.findall('item')
        self.assertEqual(lst[0].text, 'apple')
        self.assertEqual(lst[1].text, 'banana')
        self.assertEqual(lst[2].text, 'orange')

        os.remove('test.xml')

    def test_read_xml_2(self):
        with open('test.xml', 'w') as f:
            f.write('<root>\n    <item>aaa</item>\n    <item>bbb</item>\n    <item>ccc</item>\n</root>')
        self.xml_file = 'test.xml'
        self.processor = XMLProcessor(self.xml_file)
        tree = ET.parse(self.processor.file_name)
        self.processor.root = tree.getroot()

        root = self.processor.read_xml()
        self.assertIsNotNone(root)
        lst = root.findall('item')
        self.assertEqual(lst[0].text, 'aaa')
        self.assertEqual(lst[1].text, 'bbb')
        self.assertEqual(lst[2].text, 'ccc')

        os.remove('test.xml')

    def test_read_xml_3(self):
        with open('test.xml', 'w') as f:
            f.write('<root>\n    <item>apple</item>\n</root>')
        self.xml_file = 'test.xml'
        self.processor = XMLProcessor(self.xml_file)
        tree = ET.parse(self.processor.file_name)
        self.processor.root = tree.getroot()

        root = self.processor.read_xml()
        self.assertIsNotNone(root)
        lst = root.findall('item')
        self.assertEqual(lst[0].text, 'apple')

        os.remove('test.xml')

    def test_read_xml_4(self):
        with open('test.xml', 'w') as f:
            f.write('<root>\n    <item>apple</item>\n    <item>banana</item>\n</root>')
        self.xml_file = 'test.xml'
        self.processor = XMLProcessor(self.xml_file)
        tree = ET.parse(self.processor.file_name)
        self.processor.root = tree.getroot()

        root = self.processor.read_xml()
        self.assertIsNotNone(root)
        lst = root.findall('item')
        self.assertEqual(lst[0].text, 'apple')
        self.assertEqual(lst[1].text, 'banana')

        os.remove('test.xml')

    def test_read_xml_5(self):
        with open('test.xml', 'w') as f:
            f.write('<root>\n    <item>apple</item>\n    <item>orange</item>\n</root>')
        self.xml_file = 'test.xml'
        self.processor = XMLProcessor(self.xml_file)
        tree = ET.parse(self.processor.file_name)
        self.processor.root = tree.getroot()

        root = self.processor.read_xml()
        self.assertIsNotNone(root)
        lst = root.findall('item')
        self.assertEqual(lst[0].text, 'apple')
        self.assertEqual(lst[1].text, 'orange')

        os.remove('test.xml')

    def test_read_xml_6(self):
        self.xml_file = ''
        self.processor = XMLProcessor(self.xml_file)

        root = self.processor.read_xml()
        self.assertIsNone(root)
```

- ERROR: test_read_xml_6: FileNotFoundError: XML file '' not found.

<details><summary>The judges (open after the label)</summary>

Verdict of v1: OK

Reason: The method parses `self.file_name`, stores and returns the root element, and handles missing files and malformed XML with informative exceptions. This matches the documented behavior for a valid XML file.

</details>

## D14: Statistics3.correlation (ClassEval_81, run C2-9b-4k-r1)

Docstring:

```python
@staticmethod
    def correlation(x, y):
        """
        calculates the correlation of the given list.
        :param x: the given list, list.
        :param y: the given list, list.
        :return: the correlation of the given list, float.
        >>> statistics3 = Statistics3()
        >>> statistics3.correlation([1, 2, 3], [4, 5, 6])
        1.0

        """
```

The 9B's first version:

```python
@staticmethod
def correlation(x, y):
    """
    calculates the correlation of the given list.
    :param x: the given list, list.
    :param y: the given list, list.
    :return: the correlation of the given list, float.
    >>> statistics3 = Statistics3()
    >>> statistics3.correlation([1, 2, 3], [4, 5, 6])
    1.0

    """
    if not x or not y or len(x) != len(y):
        return 0.0

    n = len(x)

    # Calculate means
    x_mean = sum(x) / n
    y_mean = sum(y) / n

    # Calculate numerator and denominator components
    numerator = sum((xi - x_mean) * (yi - y_mean) for xi, yi in zip(x, y))
    denominator_x = sum((xi - x_mean) ** 2 for xi in x)
    denominator_y = sum((yi - y_mean) ** 2 for yi in y)

    denominator = math.sqrt(denominator_x * denominator_y)

    if denominator == 0:
        return 0.0

    return numerator / denominator
```

<details><summary>The whole class, with the first version of every method</summary>

```python
import math

class Statistics3:

    @staticmethod
    def median(data):
        """
        calculates the median of the given list.
        :param data: the given list, list.
        :return: the median of the given list, float.
        >>> statistics3 = Statistics3()
        >>> statistics3.median([1, 2, 3, 4])
        2.5

        """
        sorted_data = sorted(data)
        n = len(sorted_data)
        if n == 0:
            return None
        if n % 2 == 1:
            return float(sorted_data[n // 2])
        else:
            return float((sorted_data[n // 2 - 1] + sorted_data[n // 2]) / 2)

    @staticmethod
    def mode(data):
        """
        calculates the mode of the given list.
        :param data: the given list, list.
        :return: the mode of the given list, list.
        >>> statistics3 = Statistics3()
        >>> statistics3.mode([1, 2, 3, 3])
        [3]

        """
        from collections import Counter
        if not data:
            return []
        counts = Counter(data)
        max_count = max(counts.values())
        return [item for item, count in counts.items() if count == max_count]

    @staticmethod
    def correlation(x, y):
        """
        calculates the correlation of the given list.
        :param x: the given list, list.
        :param y: the given list, list.
        :return: the correlation of the given list, float.
        >>> statistics3 = Statistics3()
        >>> statistics3.correlation([1, 2, 3], [4, 5, 6])
        1.0

        """
        if not x or not y or len(x) != len(y):
            return 0.0

        n = len(x)

        # Calculate means
        x_mean = sum(x) / n
        y_mean = sum(y) / n

        # Calculate numerator and denominator components
        numerator = sum((xi - x_mean) * (yi - y_mean) for xi, yi in zip(x, y))
        denominator_x = sum((xi - x_mean) ** 2 for xi in x)
        denominator_y = sum((yi - y_mean) ** 2 for yi in y)

        denominator = math.sqrt(denominator_x * denominator_y)

        if denominator == 0:
            return 0.0

        return numerator / denominator

    @staticmethod
    def mean(data):
        return None

    @staticmethod
    def correlation_matrix(data):
        """
        calculates the correlation matrix of the given list.
        :param data: the given list, list.
        :return: the correlation matrix of the given list, list.
        >>> statistics3 = Statistics3()
        >>> statistics3.correlation_matrix([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
        [[1.0, 1.0, 1.0], [1.0, 1.0, 1.0], [1.0, 1.0, 1.0]]

        """
        if not data or len(data) == 0:
            return []

        n = len(data)
        result = [[0.0] * n for _ in range(n)]

        for i in range(n):
            for j in range(n):
                if i == j:
                    result[i][j] = 1.0
                else:
                    result[i][j] = Statistics3.correlation(data[i], data[j])

        return result

    @staticmethod
    def standard_deviation(data):
        """
        calculates the standard deviation of the given list.
        :param data: the given list, list.
        :return: the standard deviation of the given list, float.
        >>> statistics3 = Statistics3()
        >>> statistics3.standard_deviation([1, 2, 3])
        1.0

        """
        if not data:
            return 0.0

        n = len(data)
        mean = sum(data) / n
        variance = sum((x - mean) ** 2 for x in data) / (n - 1)

        return math.sqrt(variance)

    @staticmethod
    def z_score(data):
        """
        calculates the z-score of the given list.
        :param data: the given list, list.
        :return: the z-score of the given list, list.
        >>> statistics3 = Statistics3()
        >>> statistics3.z_score([1, 2, 3, 4])
        [-1.161895003862225, -0.3872983346207417, 0.3872983346207417, 1.161895003862225]
        """
        if not data or len(data) == 1:
            return []

        n = len(data)
        mean = sum(data) / n

        variance = sum((x - mean) ** 2 for x in data) / (n - 1)
        std_dev = math.sqrt(variance)

        if std_dev == 0:
            return [0.0] * n

        return [(x - mean) / std_dev for x in data]

```

</details>

Tests of the method: **fail**

```python
class Statistics3TestCorrelation(unittest.TestCase):
    def test_correlation(self):
        statistics3 = Statistics3()
        self.assertEqual(statistics3.correlation([1, 2, 3], [4, 5, 6]), 1.0)

    def test_correlation_2(self):
        statistics3 = Statistics3()
        self.assertEqual(statistics3.correlation([1, 2, 3, 4], [5, 6, 7, 8]), 1.0)

    def test_correlation_3(self):
        statistics3 = Statistics3()
        self.assertEqual(statistics3.correlation([1, 2, 3], [1,2,3]), 1.0)

    def test_correlation_4(self):
        statistics3 = Statistics3()
        self.assertEqual(statistics3.correlation([1, 1,1], [2,2,2]), None)

    def test_correlation_5(self):
        statistics3 = Statistics3()
        self.assertEqual(statistics3.correlation([1, 1,1], [1,1,1]), None)
```

- FAIL: test_correlation_4: AssertionError: 0.0 != None
- FAIL: test_correlation_5: AssertionError: 0.0 != None

<details><summary>The judges (open after the label)</summary>

Verdict of v1: OK

Reason: The method computes the Pearson correlation for equal-length, nonempty numeric lists and returns 0.0 for empty, mismatched, or constant inputs where the correlation is undefined. This matches the documented purpose and example.

</details>

## D15: StockPortfolioTracker.add_stock (ClassEval_82, run C2-9b-4k-r1)

Docstring:

```python
def add_stock(self, stock):
    """
    Add a stock to the portfolio.
    :param stock: a dictionary with keys "name", "price", and "quantity"
    >>> tracker = StockPortfolioTracker(10000.0)
    >>> tracker.add_stock({"name": "AAPL", "price": 150.0, "quantity": 10})
    >>> tracker.portfolio
    [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]

    """
```

The 9B's first version:

```python
def add_stock(self, stock):
    self.portfolio.append(stock)
```

<details><summary>The whole class, with the first version of every method</summary>

```python


class StockPortfolioTracker: 
    def __init__(self, cash_balance):
        """
        Initialize the StockPortfolioTracker class with a cash balance and an empty portfolio.
        """
        self.portfolio = []
        self.cash_balance = cash_balance

    def add_stock(self, stock):
        self.portfolio.append(stock)

    def remove_stock(self, stock):
        """
        Remove a stock from the portfolio.
        :param stock: a dictionary with keys "name", "price", and "quantity"
        >>> tracker = StockPortfolioTracker(10000.0)
        >>> tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        >>> tracker.remove_stock({"name": "AAPL", "price": 150.0, "quantity": 10})
        True
        >>> tracker.portfolio
        []

        """
        for i in range(len(self.portfolio)):
            if self.portfolio[i]["name"] == stock["name"]:
                del self.portfolio[i]
                return True
        return False

    def buy_stock(self, stock):
        return None

    def sell_stock(self, stock):
        """
        Sell a stock and remove it from the portfolio and add the cash to the cash balance.
        :param stock: a dictionary with keys "name", "price", and "quantity"
        :param quantity: the quantity of the stock to sell,int.
        :return: True if the stock was sold successfully, False if the quantity of the stock is not enough.
        >>> tracker = StockPortfolioTracker(10000.0)
        >>> tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        >>> tracker.sell_stock({"name": "AAPL", "price": 150.0, "quantity": 10})
        True
        >>> tracker.portfolio
        []

        """
        found_index = None
        for i in range(len(self.portfolio)):
            if self.portfolio[i]["name"] == stock["name"]:
                found_index = i
                break

        if found_index is None:
            return False

        available_quantity = self.portfolio[found_index]["quantity"]
        quantity_to_sell = stock["quantity"]

        if available_quantity >= quantity_to_sell:
            # Calculate the cash received
            revenue = quantity_to_sell * stock["price"]

            # Reduce the quantity
            self.portfolio[found_index]["quantity"] -= quantity_to_sell

            # If quantity is 0, remove from portfolio
            if self.portfolio[found_index]["quantity"] == 0:
                del self.portfolio[found_index]
            else:
                # Remove if negative or zero to be safe
                if self.portfolio[found_index]["quantity"] <= 0:
                    del self.portfolio[found_index]

            # Add revenue to cash balance
            self.cash_balance += revenue
            return True
        return False

    def calculate_portfolio_value(self):
        """
        Calculate the total value of the portfolio.
        :return: the total value of the portfolio, float.
        >>> tracker = StockPortfolioTracker(10000.0)
        >>> tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        >>> tracker.calculate_portfolio_value()
        11500.0
        """
        total_value = 0.0
        for stock in self.portfolio:
            total_value += stock["price"] * stock["quantity"]
        return total_value

    def get_portfolio_summary(self):
        """
        Get a summary of the portfolio.
        :return: a tuple of the total value of the portfolio and a list of dictionaries with keys "name" and "value"
        >>> tracker = StockPortfolioTracker(10000.0)
        >>> tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        >>> tracker.get_portfolio_summary()
        (11500.0, [{'name': 'AAPL', 'value': 1500.0}])

        """
        # Calculate total portfolio value (cash + stocks)
        total_value = self.calculate_portfolio_value()

        # Create list of stock summaries
        stock_summaries = []
        for stock in self.portfolio:
            stock_summaries.append({
                "name": stock["name"],
                "value": stock["price"] * stock["quantity"]
            })

        return (total_value, stock_summaries)

    def get_stock_value(self, stock):
        """
        Get the value of a stock.
        :param stock: a dictionary with keys "name", "price", and "quantity"
        :return: the value of the stock, float.
        >>> tracker = StockPortfolioTracker(10000.0)
        >>> tracker.get_stock_value({"name": "AAPL", "price": 150.0, "quantity": 10})
        1500.0

        """
        return stock["price"] * stock["quantity"]

```

</details>

Tests of the method: **fail**

```python
class StockPortfolioTrackerTestAddStock(unittest.TestCase):
    def test_add_stock(self):
        tracker = StockPortfolioTracker(10000.0)
        tracker.add_stock({"name": "AAPL", "price": 150.0, "quantity": 10})
        self.assertEqual(tracker.portfolio, [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}])

    def test_add_stock_2(self):
        tracker = StockPortfolioTracker(10000.0)
        tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        tracker.add_stock({"name": "AAPL", "price": 150.0, "quantity": 10})
        self.assertEqual(tracker.portfolio, [{'name': 'AAPL', 'price': 150.0, 'quantity': 20}])

    def test_add_stock_3(self):
        tracker = StockPortfolioTracker(10000.0)
        tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        tracker.add_stock({"name": "MSFT", "price": 150.0, "quantity": 10})
        self.assertEqual(tracker.portfolio, [{'name': 'AAPL', 'price': 150.0, 'quantity': 10},
                                             {'name': 'MSFT', 'price': 150.0, 'quantity': 10}])

    def test_add_stock_4(self):
        tracker = StockPortfolioTracker(10000.0)
        tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        tracker.add_stock({"name": "AAPL", "price": 150.0, "quantity": 10})
        tracker.add_stock({"name": "MSFT", "price": 150.0, "quantity": 10})
        self.assertEqual(tracker.portfolio, [{'name': 'AAPL', 'price': 150.0, 'quantity': 20},
                                             {'name': 'MSFT', 'price': 150.0, 'quantity': 10}])

    def test_add_stock_5(self):
        tracker = StockPortfolioTracker(10000.0)
        tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        tracker.add_stock({"name": "AAPL", "price": 150.0, "quantity": 10})
        tracker.add_stock({"name": "MSFT", "price": 150.0, "quantity": 10})
        tracker.add_stock({"name": "MSFT", "price": 150.0, "quantity": 10})
        self.assertEqual(tracker.portfolio, [{'name': 'AAPL', 'price': 150.0, 'quantity': 20},
                                             {'name': 'MSFT', 'price': 150.0, 'quantity': 20}])
```

- FAIL: test_add_stock_2: AssertionError: Lists differ: [{'na[32 chars]antity': 10}, {'name': 'AAPL', 'price': 150.0, 'quantity': 10}] != [{'na[32 chars]antity': 20}]
- FAIL: test_add_stock_4: AssertionError: Lists differ: [{'na[36 chars]ty': 10}, {'name': 'AAPL', 'price': 150.0, 'qu[58 chars] 10}] != [{'na[36 chars]ty': 20}, {'name': 'MSFT', 'price': 150.0, 'quantity': 10}]
- FAIL: test_add_stock_5: AssertionError: Lists differ: [{'na[36 chars]ty': 10}, {'name': 'AAPL', 'price': 150.0, 'qu[108 chars] 10}] != [{'na[36 chars]ty': 20}, {'name': 'MSFT', 'price': 150.0, 'quantity': 20}]

<details><summary>The judges (open after the label)</summary>

Verdict of v1: OK

Reason: The method appends the supplied stock dictionary to `self.portfolio`, matching the documented behavior and example.

</details>

## D16: StockPortfolioTracker.sell_stock (ClassEval_82, run C2-9b-4k-r1)

Docstring:

```python
def sell_stock(self, stock):
    """
    Sell a stock and remove it from the portfolio and add the cash to the cash balance.
    :param stock: a dictionary with keys "name", "price", and "quantity"
    :param quantity: the quantity of the stock to sell,int.
    :return: True if the stock was sold successfully, False if the quantity of the stock is not enough.
    >>> tracker = StockPortfolioTracker(10000.0)
    >>> tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
    >>> tracker.sell_stock({"name": "AAPL", "price": 150.0, "quantity": 10})
    True
    >>> tracker.portfolio
    []

    """
```

The 9B's first version:

```python
def sell_stock(self, stock):
    """
    Sell a stock and remove it from the portfolio and add the cash to the cash balance.
    :param stock: a dictionary with keys "name", "price", and "quantity"
    :param quantity: the quantity of the stock to sell,int.
    :return: True if the stock was sold successfully, False if the quantity of the stock is not enough.
    >>> tracker = StockPortfolioTracker(10000.0)
    >>> tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
    >>> tracker.sell_stock({"name": "AAPL", "price": 150.0, "quantity": 10})
    True
    >>> tracker.portfolio
    []

    """
    found_index = None
    for i in range(len(self.portfolio)):
        if self.portfolio[i]["name"] == stock["name"]:
            found_index = i
            break

    if found_index is None:
        return False

    available_quantity = self.portfolio[found_index]["quantity"]
    quantity_to_sell = stock["quantity"]

    if available_quantity >= quantity_to_sell:
        # Calculate the cash received
        revenue = quantity_to_sell * stock["price"]

        # Reduce the quantity
        self.portfolio[found_index]["quantity"] -= quantity_to_sell

        # If quantity is 0, remove from portfolio
        if self.portfolio[found_index]["quantity"] == 0:
            del self.portfolio[found_index]
        else:
            # Remove if negative or zero to be safe
            if self.portfolio[found_index]["quantity"] <= 0:
                del self.portfolio[found_index]

        # Add revenue to cash balance
        self.cash_balance += revenue
        return True
    return False
```

<details><summary>The whole class, with the first version of every method</summary>

```python


class StockPortfolioTracker: 
    def __init__(self, cash_balance):
        """
        Initialize the StockPortfolioTracker class with a cash balance and an empty portfolio.
        """
        self.portfolio = []
        self.cash_balance = cash_balance

    def add_stock(self, stock):
        self.portfolio.append(stock)

    def remove_stock(self, stock):
        """
        Remove a stock from the portfolio.
        :param stock: a dictionary with keys "name", "price", and "quantity"
        >>> tracker = StockPortfolioTracker(10000.0)
        >>> tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        >>> tracker.remove_stock({"name": "AAPL", "price": 150.0, "quantity": 10})
        True
        >>> tracker.portfolio
        []

        """
        for i in range(len(self.portfolio)):
            if self.portfolio[i]["name"] == stock["name"]:
                del self.portfolio[i]
                return True
        return False

    def buy_stock(self, stock):
        return None

    def sell_stock(self, stock):
        """
        Sell a stock and remove it from the portfolio and add the cash to the cash balance.
        :param stock: a dictionary with keys "name", "price", and "quantity"
        :param quantity: the quantity of the stock to sell,int.
        :return: True if the stock was sold successfully, False if the quantity of the stock is not enough.
        >>> tracker = StockPortfolioTracker(10000.0)
        >>> tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        >>> tracker.sell_stock({"name": "AAPL", "price": 150.0, "quantity": 10})
        True
        >>> tracker.portfolio
        []

        """
        found_index = None
        for i in range(len(self.portfolio)):
            if self.portfolio[i]["name"] == stock["name"]:
                found_index = i
                break

        if found_index is None:
            return False

        available_quantity = self.portfolio[found_index]["quantity"]
        quantity_to_sell = stock["quantity"]

        if available_quantity >= quantity_to_sell:
            # Calculate the cash received
            revenue = quantity_to_sell * stock["price"]

            # Reduce the quantity
            self.portfolio[found_index]["quantity"] -= quantity_to_sell

            # If quantity is 0, remove from portfolio
            if self.portfolio[found_index]["quantity"] == 0:
                del self.portfolio[found_index]
            else:
                # Remove if negative or zero to be safe
                if self.portfolio[found_index]["quantity"] <= 0:
                    del self.portfolio[found_index]

            # Add revenue to cash balance
            self.cash_balance += revenue
            return True
        return False

    def calculate_portfolio_value(self):
        """
        Calculate the total value of the portfolio.
        :return: the total value of the portfolio, float.
        >>> tracker = StockPortfolioTracker(10000.0)
        >>> tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        >>> tracker.calculate_portfolio_value()
        11500.0
        """
        total_value = 0.0
        for stock in self.portfolio:
            total_value += stock["price"] * stock["quantity"]
        return total_value

    def get_portfolio_summary(self):
        """
        Get a summary of the portfolio.
        :return: a tuple of the total value of the portfolio and a list of dictionaries with keys "name" and "value"
        >>> tracker = StockPortfolioTracker(10000.0)
        >>> tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        >>> tracker.get_portfolio_summary()
        (11500.0, [{'name': 'AAPL', 'value': 1500.0}])

        """
        # Calculate total portfolio value (cash + stocks)
        total_value = self.calculate_portfolio_value()

        # Create list of stock summaries
        stock_summaries = []
        for stock in self.portfolio:
            stock_summaries.append({
                "name": stock["name"],
                "value": stock["price"] * stock["quantity"]
            })

        return (total_value, stock_summaries)

    def get_stock_value(self, stock):
        """
        Get the value of a stock.
        :param stock: a dictionary with keys "name", "price", and "quantity"
        :return: the value of the stock, float.
        >>> tracker = StockPortfolioTracker(10000.0)
        >>> tracker.get_stock_value({"name": "AAPL", "price": 150.0, "quantity": 10})
        1500.0

        """
        return stock["price"] * stock["quantity"]

```

</details>

Tests of the method: **pass**

```python
class StockPortfolioTrackerTestSellStock(unittest.TestCase):
    def test_sell_stock(self):
        tracker = StockPortfolioTracker(10000.0)
        tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        self.assertEqual(tracker.sell_stock({"name": "AAPL", "price": 150.0, "quantity": 9}), True)
        self.assertEqual(tracker.portfolio, [{"name": "AAPL", "price": 150.0, "quantity": 1}])
        self.assertEqual(tracker.cash_balance, 11350.0)

    def test_sell_stock_2(self):
        tracker = StockPortfolioTracker(10000.0)
        tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 10}]
        self.assertEqual(tracker.sell_stock({"name": "AAPL", "price": 150.0, "quantity": 20}), False)
        self.assertEqual(tracker.portfolio, [{"name": "AAPL", "price": 150.0, "quantity": 10}])
        self.assertEqual(tracker.cash_balance, 10000.0)

    def test_sell_stock_3(self):
        tracker = StockPortfolioTracker(10000.0)
        self.assertEqual(tracker.sell_stock({"name": "AAPL", "price": 150.0, "quantity": 10}), False)
        self.assertEqual(tracker.portfolio, [])
        self.assertEqual(tracker.cash_balance, 10000.0)

    def test_sell_stock_4(self):
        tracker = StockPortfolioTracker(10000.0)
        tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 20}]
        self.assertEqual(tracker.sell_stock({"name": "AAPL", "price": 150.0, "quantity": 20}), True)
        self.assertEqual(tracker.portfolio, [])
        self.assertEqual(tracker.cash_balance, 13000.0)

    def test_sell_stock_5(self):
        tracker = StockPortfolioTracker(10000.0)
        tracker.portfolio = [{'name': 'AAPL', 'price': 150.0, 'quantity': 20},
                             {'name': 'MSFT', 'price': 150.0, 'quantity': 10}]
        self.assertEqual(tracker.sell_stock({"name": "AAPL", "price": 150.0, "quantity": 20}), True)
        self.assertEqual(tracker.portfolio, [{'name': 'MSFT', 'price': 150.0, 'quantity': 10}])
        self.assertEqual(tracker.cash_balance, 13000.0)
```

<details><summary>The judges (open after the label)</summary>

Verdict of v1: NOT OK

Reason: A negative `stock["quantity"]` passes the availability check, then increases the portfolio quantity and decreases cash while returning `True`—the opposite of a sale. Reject non-positive quantities before changing either the portfolio or cash balance.

The 9B rewrote the method; tests of the new version: pass

</details>

## D17: JSONProcessor.read_json (ClassEval_50, run C2-9b-4k-r1)

Docstring:

```python
def read_json(self, file_path):
    """
    Read a JSON file and return the data.
    :param file_path: str, the path of the JSON file.
    :return: dict, the data from the JSON file if read successfully, or return -1 if an error occurs during the reading process.
                return 0 if the file does not exist.
    >>> json.read_json('test.json')
    {'name': 'test', 'age': 14}
    """
```

The 9B's first version:

```python
def read_json(self, file_path):
    """
    Read a JSON file and return the data.
    :param file_path: str, the path of the JSON file.
    :return: dict, the data from the JSON file if read successfully, or return -1 if an error occurs during the reading process.
                    return 0 if the file does not exist.
    >>> json.read_json('test.json')
    {'name': 'test', 'age': 14}
    """
    try:
        if not os.path.exists(file_path):
            return 0
        with open(file_path, 'r') as f:
            return json.load(f)
    except (IOError, json.JSONDecodeError, FileNotFoundError):
        return -1
```

<details><summary>The whole class, with the first version of every method</summary>

```python
import json
import os

class JSONProcessor:

    def read_json(self, file_path):
        """
        Read a JSON file and return the data.
        :param file_path: str, the path of the JSON file.
        :return: dict, the data from the JSON file if read successfully, or return -1 if an error occurs during the reading process.
                        return 0 if the file does not exist.
        >>> json.read_json('test.json')
        {'name': 'test', 'age': 14}
        """
        try:
            if not os.path.exists(file_path):
                return 0
            with open(file_path, 'r') as f:
                return json.load(f)
        except (IOError, json.JSONDecodeError, FileNotFoundError):
            return -1

    def write_json(self, data, file_path):
        """
        Write data to a JSON file and save it to the given path.

        :param data: dict, the data to be written to the JSON file.
        :param file_path: str, the path of the JSON file.
        :return: 1 if the writing process is successful, or -1, if an error occurs during the writing process.
        >>> json.write_json({'key1': 'value1', 'key2': 'value2'}, 'test.json')
        1
        >>> json.read_json('test.json')
        {'key1': 'value1', 'key2': 'value2'}
        """
        try:
            with open(file_path, 'w') as f:
                json.dump(data, f)
            return 1
        except (IOError, TypeError):
            return -1

    def process_json(self, file_path, remove_key):
        """
        read a JSON file and process the data by removing a specified key and rewrite the modified data back to the file.

        :param file_path: str, the path of the JSON file.
        :param remove_key: str, the key to be removed.
        :return: 1, if the specified key is successfully removed and the data is written back.
                        0, if the file does not exist or the specified key does not exist in the data.
        >>> json.read_json('test.json')
        {'key1': 'value1', 'key2': 'value2'}
        >>> json.process_json('test.json', 'key1')
        1
        >>> json.read_json('test.json')
        {'key2': 'value2'}
        """
        try:
            # Check if file exists first
            if not os.path.exists(file_path):
                return 0

            # Read the JSON data
            with open(file_path, 'r') as f:
                data = json.load(f)

            # Check if the key exists in the data
            if remove_key in data:
                del data[remove_key]

            # Write the modified data back to the file
            with open(file_path, 'w') as f:
                json.dump(data, f)

            return 1
        except (IOError, TypeError, ValueError, FileNotFoundError, KeyError, json.JSONDecodeError):
            return -1

```

</details>

Tests of the method: **pass**

```python
class JSONProcessorTestReadJson(unittest.TestCase):
    def setUp(self):
        self.processor = JSONProcessor()
        self.test_data = {
            "key1": "value1",
            "key2": "value2",
            "key3": "value3"
        }
        self.file_path = "test.json"

    def tearDown(self):
        if os.path.exists(self.file_path):
            os.remove(self.file_path)

    # file exists
    def test_read_json_1(self):
        with open(self.file_path, 'w') as file:
            json.dump(self.test_data, file)
        result = self.processor.read_json(self.file_path)
        self.assertEqual(result, self.test_data)

    # file not exists
    def test_read_json_2(self):
        result = self.processor.read_json(self.file_path)
        self.assertEqual(result, 0)

    # invalid json file
    def test_read_json_3(self):
        with open(self.file_path, 'w') as file:
            file.write("Invalid JSON")
        result = self.processor.read_json(self.file_path)
        self.assertEqual(result, -1)

    def test_read_json_4(self):
        result = self.processor.read_json('wrong')
        self.assertEqual(result, 0)

    def test_read_json_5(self):
        result = self.processor.read_json('abcd')
        self.assertEqual(result, 0)
```

<details><summary>The judges (open after the label)</summary>

Verdict of v1: NOT OK

Reason: The method can raise `UnicodeDecodeError` when the file contains invalid text encoding, even though the docstring says reading errors return `-1`. Catch that exception as well (or otherwise handle decoding errors) and return `-1`.

The 9B rewrote the method; tests of the new version: pass

</details>

## D18: Statistics3.standard_deviation (ClassEval_81, run C2-9b-4k-r1)

Docstring:

```python
@staticmethod
    def standard_deviation(data):
        """
        calculates the standard deviation of the given list.
        :param data: the given list, list.
        :return: the standard deviation of the given list, float.
        >>> statistics3 = Statistics3()
        >>> statistics3.standard_deviation([1, 2, 3])
        1.0

        """
```

The 9B's first version:

```python
@staticmethod
def standard_deviation(data):
    """
    calculates the standard deviation of the given list.
    :param data: the given list, list.
    :return: the standard deviation of the given list, float.
    >>> statistics3 = Statistics3()
    >>> statistics3.standard_deviation([1, 2, 3])
    1.0

    """
    if not data:
        return 0.0

    n = len(data)
    mean = sum(data) / n
    variance = sum((x - mean) ** 2 for x in data) / (n - 1)

    return math.sqrt(variance)
```

<details><summary>The whole class, with the first version of every method</summary>

```python
import math

class Statistics3:

    @staticmethod
    def median(data):
        """
        calculates the median of the given list.
        :param data: the given list, list.
        :return: the median of the given list, float.
        >>> statistics3 = Statistics3()
        >>> statistics3.median([1, 2, 3, 4])
        2.5

        """
        sorted_data = sorted(data)
        n = len(sorted_data)
        if n == 0:
            return None
        if n % 2 == 1:
            return float(sorted_data[n // 2])
        else:
            return float((sorted_data[n // 2 - 1] + sorted_data[n // 2]) / 2)

    @staticmethod
    def mode(data):
        """
        calculates the mode of the given list.
        :param data: the given list, list.
        :return: the mode of the given list, list.
        >>> statistics3 = Statistics3()
        >>> statistics3.mode([1, 2, 3, 3])
        [3]

        """
        from collections import Counter
        if not data:
            return []
        counts = Counter(data)
        max_count = max(counts.values())
        return [item for item, count in counts.items() if count == max_count]

    @staticmethod
    def correlation(x, y):
        """
        calculates the correlation of the given list.
        :param x: the given list, list.
        :param y: the given list, list.
        :return: the correlation of the given list, float.
        >>> statistics3 = Statistics3()
        >>> statistics3.correlation([1, 2, 3], [4, 5, 6])
        1.0

        """
        if not x or not y or len(x) != len(y):
            return 0.0

        n = len(x)

        # Calculate means
        x_mean = sum(x) / n
        y_mean = sum(y) / n

        # Calculate numerator and denominator components
        numerator = sum((xi - x_mean) * (yi - y_mean) for xi, yi in zip(x, y))
        denominator_x = sum((xi - x_mean) ** 2 for xi in x)
        denominator_y = sum((yi - y_mean) ** 2 for yi in y)

        denominator = math.sqrt(denominator_x * denominator_y)

        if denominator == 0:
            return 0.0

        return numerator / denominator

    @staticmethod
    def mean(data):
        return None

    @staticmethod
    def correlation_matrix(data):
        """
        calculates the correlation matrix of the given list.
        :param data: the given list, list.
        :return: the correlation matrix of the given list, list.
        >>> statistics3 = Statistics3()
        >>> statistics3.correlation_matrix([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
        [[1.0, 1.0, 1.0], [1.0, 1.0, 1.0], [1.0, 1.0, 1.0]]

        """
        if not data or len(data) == 0:
            return []

        n = len(data)
        result = [[0.0] * n for _ in range(n)]

        for i in range(n):
            for j in range(n):
                if i == j:
                    result[i][j] = 1.0
                else:
                    result[i][j] = Statistics3.correlation(data[i], data[j])

        return result

    @staticmethod
    def standard_deviation(data):
        """
        calculates the standard deviation of the given list.
        :param data: the given list, list.
        :return: the standard deviation of the given list, float.
        >>> statistics3 = Statistics3()
        >>> statistics3.standard_deviation([1, 2, 3])
        1.0

        """
        if not data:
            return 0.0

        n = len(data)
        mean = sum(data) / n
        variance = sum((x - mean) ** 2 for x in data) / (n - 1)

        return math.sqrt(variance)

    @staticmethod
    def z_score(data):
        """
        calculates the z-score of the given list.
        :param data: the given list, list.
        :return: the z-score of the given list, list.
        >>> statistics3 = Statistics3()
        >>> statistics3.z_score([1, 2, 3, 4])
        [-1.161895003862225, -0.3872983346207417, 0.3872983346207417, 1.161895003862225]
        """
        if not data or len(data) == 1:
            return []

        n = len(data)
        mean = sum(data) / n

        variance = sum((x - mean) ** 2 for x in data) / (n - 1)
        std_dev = math.sqrt(variance)

        if std_dev == 0:
            return [0.0] * n

        return [(x - mean) / std_dev for x in data]

```

</details>

Tests of the method: **pass**

```python
class Statistics3TestStandardDeviation(unittest.TestCase):
    def test_standard_deviation(self):
        statistics3 = Statistics3()
        self.assertEqual(statistics3.standard_deviation([1, 2, 3]), 1.0)

    def test_standard_deviation_2(self):
        statistics3 = Statistics3()
        self.assertEqual(statistics3.standard_deviation([1, 1, 1]), 0.0)

    def test_standard_deviation_3(self):
        statistics3 = Statistics3()
        self.assertEqual(statistics3.standard_deviation([1, 1]), 0.0)

    def test_standard_deviation_4(self):
        statistics3 = Statistics3()
        self.assertEqual(statistics3.standard_deviation([1, 1, 1, 1]), 0.0)

    def test_standard_deviation_5(self):
        statistics3 = Statistics3()
        self.assertEqual(statistics3.standard_deviation([1, 1, 2, 1, 4]), 1.3038404810405297)
```

<details><summary>The judges (open after the label)</summary>

Verdict of v1: NOT OK

Reason: The method matches the sample’s sample-standard-deviation convention, but a one-element list makes `n - 1` zero and raises `ZeroDivisionError`. Handle that case explicitly, for example by returning `0.0` if that is the intended convention.

The 9B rewrote the method; tests of the new version: pass

</details>

## D19: PageUtil.get_page_info (ClassEval_68, run C2-9b-4k-r1)

Docstring:

```python
def get_page_info(self, page_number):
    """
    Retrieve information about a specific page.
    :param page_number: int, the page number to fetch information about
    :return: dict, containing page information such as current page number, total pages, etc.
    >>> page_util = PageUtil([1, 2, 3, 4], 1)
    >>> page_util.get_page_info(1)
    >>> {
    >>>     "current_page": 1,
    >>>     "per_page": 1,
    >>>     "total_pages": 4,
    >>>     "total_items": 4,
    >>>     "has_previous": False,
    >>>     "has_next": True,
    >>>     "data": [1]
    >>> }

    """
```

The 9B's first version:

```python
def get_page_info(self, page_number):
    """
    Retrieve information about a specific page.
    :param page_number: int, the page number to fetch information about
    :return: dict, containing page information such as current page number, total pages, etc.
    >>> page_util = PageUtil([1, 2, 3, 4], 1)
    >>> page_util.get_page_info(1)
    {
        "current_page": 1,
        "per_page": 1,
        "total_pages": 4,
        "total_items": 4,
        "has_previous": False,
        "has_next": True,
        "data": [1]
    }
    """
    if page_number < 1 or page_number > self.total_pages:
        return {
            "current_page": page_number,
            "per_page": self.page_size,
            "total_pages": self.total_pages,
            "total_items": self.total_items,
            "has_previous": False,
            "has_next": False,
            "data": []
        }

    start_index = (page_number - 1) * self.page_size
    end_index = start_index + self.page_size
    data = self.data[start_index:end_index]

    has_previous = page_number > 1
    has_next = page_number < self.total_pages

    return {
        "current_page": page_number,
        "per_page": self.page_size,
        "total_pages": self.total_pages,
        "total_items": self.total_items,
        "has_previous": has_previous,
        "has_next": has_next,
        "data": data
    }
```

<details><summary>The whole class, with the first version of every method</summary>

```python


class PageUtil: 
    def __init__(self, data, page_size):
        """
        Initialize the PageUtil object with the given data and page size.
        :param data: list, the data to be paginated
        :param page_size: int, the number of items per page
        """
        self.data = data
        self.page_size = page_size
        self.total_items = len(data)
        self.total_pages = (self.total_items + page_size - 1) // page_size

    def get_page(self, page_number):
        """
        Retrieve a specific page of data.
        :param page_number: int, the page number to fetch
        :return: list, the data on the specified page
        >>> page_util = PageUtil([1, 2, 3, 4], 1)
        >>> page_util.get_page(1)
        [1]

        """
        if page_number < 1 or page_number > self.total_pages:
            return []
        start_index = (page_number - 1) * self.page_size
        end_index = start_index + self.page_size
        return self.data[start_index:end_index]

    def get_page_info(self, page_number):
        """
        Retrieve information about a specific page.
        :param page_number: int, the page number to fetch information about
        :return: dict, containing page information such as current page number, total pages, etc.
        >>> page_util = PageUtil([1, 2, 3, 4], 1)
        >>> page_util.get_page_info(1)
        {
            "current_page": 1,
            "per_page": 1,
            "total_pages": 4,
            "total_items": 4,
            "has_previous": False,
            "has_next": True,
            "data": [1]
        }
        """
        if page_number < 1 or page_number > self.total_pages:
            return {
                "current_page": page_number,
                "per_page": self.page_size,
                "total_pages": self.total_pages,
                "total_items": self.total_items,
                "has_previous": False,
                "has_next": False,
                "data": []
            }

        start_index = (page_number - 1) * self.page_size
        end_index = start_index + self.page_size
        data = self.data[start_index:end_index]

        has_previous = page_number > 1
        has_next = page_number < self.total_pages

        return {
            "current_page": page_number,
            "per_page": self.page_size,
            "total_pages": self.total_pages,
            "total_items": self.total_items,
            "has_previous": has_previous,
            "has_next": has_next,
            "data": data
        }

    def search(self, keyword):
        """
        Search for items in the data that contain the given keyword.
        :param keyword: str, the keyword to search for
        :return: dict, containing search information such as total results and matching items
        >>> page_util = PageUtil([1, 2, 3, 4], 1)
        >>> page_util.search("1")
        >>> search_info = {
        >>>     "keyword": "1",
        >>>     "total_results": 1,
        >>>     "total_pages": 1,
        >>>     "results": [1]
        >>> }
        """
        results = []
        for item in self.data:
            if isinstance(item, str):
                if keyword.lower() in item.lower():
                    results.append(item)
            elif isinstance(item, int):
                if str(item) == str(keyword):
                    results.append(item)
            else:
                item_str = str(item)
                if keyword in item_str:
                    results.append(item)

        total_results = len(results)
        total_pages_search = (total_results + self.page_size - 1) // self.page_size if self.page_size > 0 else 0

        return {
            "keyword": keyword,
            "total_results": total_results,
            "total_pages": total_pages_search,
            "results": results
        }

```

</details>

Tests of the method: **fail**

```python
class PageUtilTestGetPageInfo(unittest.TestCase):
    def setUp(self):
        self.data = [1, 2, 3, 4, 5, 6, 7, 8, 9, 10]
        self.page_size = 3
        self.page_util = PageUtil(self.data, self.page_size)

    def test_get_page_info_1(self):
        page_number = 2
        expected_info = {
            "current_page": 2,
            "per_page": 3,
            "total_pages": 4,
            "total_items": 10,
            "has_previous": True,
            "has_next": True,
            "data": [4, 5, 6]
        }
        actual_info = self.page_util.get_page_info(page_number)
        self.assertEqual(actual_info, expected_info)

    def test_get_page_info_2(self):
        page_number = 1
        expected_info = {
            "current_page": 1,
            "per_page": 3,
            "total_pages": 4,
            "total_items": 10,
            "has_previous": False,
            "has_next": True,
            "data": [1, 2, 3]
        }
        actual_info = self.page_util.get_page_info(page_number)
        self.assertEqual(actual_info, expected_info)

    def test_get_page_info_3(self):
        page_number = 3
        expected_info = {
            "current_page": 3,
            "per_page": 3,
            "total_pages": 4,
            "total_items": 10,
            "has_previous": True,
            "has_next": True,
            "data": [7, 8, 9]
        }
        actual_info = self.page_util.get_page_info(page_number)
        self.assertEqual(actual_info, expected_info)

    def test_get_page_info_4(self):
        page_number = 4
        expected_info = {
            "current_page": 4,
            "per_page": 3,
            "total_pages": 4,
            "total_items": 10,
            "has_previous": True,
            "has_next": False,
            "data": [10]
        }
        actual_info = self.page_util.get_page_info(page_number)
        self.assertEqual(actual_info, expected_info)

    def test_get_page_info_5(self):
        invalid_page_number = 5
        empty_info = {}
        actual_info = self.page_util.get_page_info(invalid_page_number)
        self.assertEqual(actual_info, empty_info)
```

- FAIL: test_get_page_info_5: AssertionError: {'current_page': 5, 'per_page': 3, 'total_[78 chars]: []} != {}

<details><summary>The judges (open after the label)</summary>

Verdict of v1: OK

Reason: For valid page numbers, it returns the requested page’s data and the expected pagination fields; for out-of-range pages, it returns empty data and marks both navigation flags false. This is consistent with `get_page`’s out-of-range behavior and uses fields defined by the class.

</details>

## D20: Hotel.get_available_rooms (ClassEval_42, run C2-9b-4k-r1)

Docstring:

```python
def get_available_rooms(self, room_type):
    """
    Get the number of specific type of available rooms.
    :param room_type: str, the room type that want to know
    :return: int, the remaining number of this type rooms.
    >>> hotel = Hotel('peace hotel', {'single': 5, 'double': 3})
    >>> hotel.get_available_rooms('single')
    5
    """
```

The 9B's first version:

```python
def get_available_rooms(self, room_type):
    """
    Get the number of specific type of available rooms.
    :param room_type: str, the room type that want to know
    :return: int, the remaining number of this type rooms.
    """
    if room_type in self.available_rooms:
        return self.available_rooms[room_type]
    else:
        return 0
```

<details><summary>The whole class, with the first version of every method</summary>

```python


class Hotel: 
    def __init__(self, name, rooms):
        """
        Initialize the three fields in Hotel System.
        name is the hotel name.
        available_rooms stores the remaining rooms in the hotel
        booked_rooms stores the rooms that have been booked and the person's name who booked rooms.
        >>> hotel.name
        'peace hotel'
        >>> hotel.available_rooms
        available_rooms = {'single': 5, 'double': 3}
        >>> hotel.booked_rooms
        {'single': {'guest 1': 2, 'guest 2':1}, 'double': {'guest1': 1}}
        """
        self.name = name
        self.available_rooms = rooms
        self.booked_rooms = {}

    def book_room(self, room_type, room_number, name):
        return None

    def check_in(self, room_type, room_number, name):
        """
        Check if the room of the specified type and number is booked by the person named name.
        Remove this name when check in successfuly(room_number is equal to specific person's booked_rooms. When the actual check in quantity (room_number) is less than the booked quantity, number in booked_rooms will be booked quantity minus actual quantity
        :param room_type: str, check in room type
        :param room_number: int, check in room number
        :param name: str, person name
        :return False: only if the room_type is not in the booked_rooms or room_number is higher than quantity in booked rooms.
        """
        if room_type not in self.booked_rooms:
            return False

        if name not in self.booked_rooms[room_type]:
            return False

        booked_quantity = self.booked_rooms[room_type][name]

        if room_number > booked_quantity:
            return False

        self.booked_rooms[room_type][name] -= room_number

        if self.booked_rooms[room_type][name] == 0:
            del self.booked_rooms[room_type][name]
            # Remove room_type from booked_rooms if no more entries
            if not self.booked_rooms[room_type]:
                del self.booked_rooms[room_type]

    def check_out(self, room_type, room_number):
        return None

    def get_available_rooms(self, room_type):
        """
        Get the number of specific type of available rooms.
        :param room_type: str, the room type that want to know
        :return: int, the remaining number of this type rooms.
        """
        if room_type in self.available_rooms:
            return self.available_rooms[room_type]
        else:
            return 0

```

</details>

Tests of the method: **fail**

```python
class HotelTestAvailableRooms(unittest.TestCase):
    def setUp(self):
        self.hotel = Hotel('Test Hotel', {'single': 3, 'double': 2, 'triple': 2})

    def test_get_available_rooms(self):
        result = self.hotel.get_available_rooms('single')
        self.assertEqual(result, 3)

    def test_get_available_rooms_2(self):
        self.hotel.book_room('single', 2, 'guest 1')
        result = self.hotel.get_available_rooms('single')
        self.assertEqual(result, 1)

    def test_get_available_rooms_3(self):
        self.hotel.book_room('single', 3, 'guest 1')
        result = self.hotel.get_available_rooms('single')
        self.assertEqual(result, 0)

    def test_get_available_rooms_4(self):
        self.hotel.book_room('single', 3, 'guest 1')
        result = self.hotel.get_available_rooms('double')
        self.assertEqual(result, 2)

    def test_get_available_rooms_5(self):
        self.hotel.book_room('single', 3, 'guest 1')
        result = self.hotel.get_available_rooms('triple')
        self.assertEqual(result, 2)
```

- FAIL: test_get_available_rooms_2: AssertionError: 3 != 1
- FAIL: test_get_available_rooms_3: AssertionError: 3 != 0

<details><summary>The judges (open after the label)</summary>

Verdict of v1: OK

Reason: The method returns the available count for a known room type and 0 when the type is absent, so it satisfies the documented behavior without relying on missing fields or methods.

</details>
