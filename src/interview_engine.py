"""
interview_engine.py
Technical Round - only CODE questions (DSA + SQL), set-wise.
"""

from typing import List, Dict, Any


QUESTION_BANK: Dict[str, List[Dict[str, Any]]] = {
    "dsa": [
        {
            "id": "dsa1", "skill": "DSA", "type": "code",
            "question": "What is the output?\n```python\ndef f(n):\n    return 1 if n <= 1 else n * f(n - 1)\nprint(f(4))\n```",
            "options": ["10", "24", "12", "Error"], "answer": 1,
        },
        {
            "id": "dsa2", "skill": "DSA", "type": "code",
            "question": "What is the time complexity of this code?\n```python\ndef search(arr, x):\n    for i in arr:\n        if i == x:\n            return True\n    return False\n```",
            "options": ["O(1)", "O(n)", "O(log n)", "O(n^2)"], "answer": 1,
        },
        {
            "id": "dsa3", "skill": "DSA", "type": "code",
            "question": "What will this print?\n```python\narr = [3, 1, 2]\narr.sort(reverse=True)\nprint(arr)\n```",
            "options": ["[1, 2, 3]", "[3, 2, 1]", "[3, 1, 2]", "Error"], "answer": 1,
        },
        {
            "id": "dsa4", "skill": "DSA", "type": "code",
            "question": "What is the output?\n```python\ns = 'hello'\nprint(s[::-1])\n```",
            "options": ["hello", "olleh", "h", "Error"], "answer": 1,
        },
        {
            "id": "dsa5", "skill": "DSA", "type": "code",
            "question": "What does this code do?\n```python\nstack = []\nstack.append(1)\nstack.append(2)\nstack.pop()\nprint(stack)\n```",
            "options": ["[2]", "[1]", "[1, 2]", "[]"], "answer": 1,
        },
        {
            "id": "dsa6", "skill": "DSA", "type": "code",
            "question": "What is the output?\n```python\nprint(sum([1, 2, 3, 4]))\n```",
            "options": ["10", "9", "24", "Error"], "answer": 0,
        },
        {
            "id": "dsa7", "skill": "DSA", "type": "code",
            "question": "What will this print?\n```python\na, b = 1, 2\na, b = b, a\nprint(a, b)\n```",
            "options": ["1 2", "2 1", "1 1", "Error"], "answer": 1,
        },
        {
            "id": "dsa8", "skill": "DSA", "type": "code",
            "question": "What is the output?\n```python\nprint(len(set([1, 1, 2, 3, 3])))\n```",
            "options": ["3", "5", "2", "Error"], "answer": 0,
        },
    ],
    "sql": [
        {
            "id": "sql1", "skill": "SQL", "type": "code",
            "question": "What does this query return?\n```sql\nSELECT COUNT(*) FROM users WHERE age > 18;\n```",
            "options": [
                "All rows in users",
                "Count of users with age greater than 18",
                "Sum of ages",
                "Error",
            ], "answer": 1,
        },
        {
            "id": "sql2", "skill": "SQL", "type": "code",
            "question": "What will this query do?\n```sql\nDELETE FROM users WHERE id = 5;\n```",
            "options": [
                "Delete table users",
                "Delete the row where id is 5",
                "Select id 5",
                "Update id 5",
            ], "answer": 1,
        },
        {
            "id": "sql3", "skill": "SQL", "type": "code",
            "question": "What is the output of this query?\n```sql\nSELECT DISTINCT department FROM employees;\n```",
            "options": [
                "All departments with duplicates",
                "Unique departments only",
                "Count of departments",
                "Error",
            ], "answer": 1,
        },
        {
            "id": "sql4", "skill": "SQL", "type": "code",
            "question": "What does this query return?\n```sql\nSELECT name FROM users ORDER BY name DESC LIMIT 1;\n```",
            "options": [
                "First name alphabetically",
                "Last name alphabetically",
                "All names",
                "Error",
            ], "answer": 1,
        },
        {
            "id": "sql5", "skill": "SQL", "type": "code",
            "question": "What does this query do?\n```sql\nUPDATE users SET age = 25 WHERE name = 'Ali';\n```",
            "options": [
                "Insert a new user",
                "Update age of user named Ali",
                "Delete user Ali",
                "Select user Ali",
            ], "answer": 1,
        },
        {
            "id": "sql6", "skill": "SQL", "type": "code",
            "question": "What will this return?\n```sql\nSELECT AVG(salary) FROM employees;\n```",
            "options": [
                "Sum of salaries",
                "Average salary",
                "Max salary",
                "Error",
            ], "answer": 1,
        },
        {
            "id": "sql7", "skill": "SQL", "type": "code",
            "question": "What does this query do?\n```sql\nSELECT * FROM orders WHERE amount BETWEEN 100 AND 500;\n```",
            "options": [
                "Orders with amount 100 or 500 only",
                "Orders with amount between 100 and 500 inclusive",
                "Orders with amount > 500",
                "Error",
            ], "answer": 1,
        },
        {
            "id": "sql8", "skill": "SQL", "type": "code",
            "question": "What will this query return?\n```sql\nSELECT department, COUNT(*) FROM employees GROUP BY department;\n```",
            "options": [
                "All employees",
                "Count of employees per department",
                "Departments only",
                "Error",
            ], "answer": 1,
        },
    ],
}


class InterviewEngine:
    """Builds set-wise CODE-ONLY quiz (DSA + SQL)."""

    SET_SIZE = 5

    def __init__(self, question_bank: Dict[str, List[Dict[str, Any]]] | None = None):
        self.question_bank = question_bank or QUESTION_BANK

    def _all_questions(self) -> List[Dict[str, Any]]:
        pool: List[Dict[str, Any]] = []
        seen = set()
        for key in ("dsa", "sql"):
            for q in self.question_bank.get(key, []):
                if q["id"] not in seen:
                    seen.add(q["id"])
                    pool.append(q)
        return pool

    def build_sets(self, skills: List[str] | None = None) -> List[Dict[str, Any]]:
        # Technical round me sirf code questions, skills se independent
        pool = self._all_questions()
        sets: List[Dict[str, Any]] = []
        size = self.SET_SIZE
        for i in range(0, len(pool), size):
            chunk = pool[i:i + size]
            sets.append({
                "name": f"Set {len(sets) + 1}",
                "questions": chunk,
            })
        return sets