from functions.run_python import run_python_file

def tests():

    test_cases = [
        run_python_file("calculator", "main.py"),
        run_python_file("calculator", "tests.py"),
        run_python_file("calculator", "../main.py"),
        run_python_file("calculator", "nonexistent.py")

    ]

    for test_case in test_cases:
        print(test_case)

if __name__ == "__main__":
    tests()
