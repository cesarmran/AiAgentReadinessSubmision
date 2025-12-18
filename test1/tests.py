def test_empty():
    assert quicksort([]) == []

def test_sorted():
    assert quicksort([1,2,3]) == [1,2,3]
