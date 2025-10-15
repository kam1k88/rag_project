
from search import search
from generate import generate_answer

def test_search():
    query = "Какие стандарты входят в серию 52633?"
    results = search(query)
    assert isinstance(results, list), "Результат должен быть списком"
    assert len(results) > 0, "Ничего не найдено"
    assert "score" in results[0], "Нет оценки score"
    print("✅ test_search прошёл")

def test_generate():
    query = "Какие стандарты входят в серию 52633?"
    answer = generate_answer(query)
    assert isinstance(answer, str), "Ответ должен быть строкой"
    assert len(answer) > 10, "Ответ слишком короткий"
    print("✅ test_generate прошёл")
    print("Ответ:\n", answer)

if __name__ == "__main__":
    test_search()
    test_generate()
