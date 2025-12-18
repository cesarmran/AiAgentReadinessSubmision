"""
Main implementation file for the algorithm assignment.
Implements a sorting algorithm with complexity analysis.
"""

def quicksort(arr):
    """
    Implements the quicksort algorithm.
    
    Args:
        arr: List of comparable elements
        
    Returns:
        Sorted list
    """
    if len(arr) <= 1:
        return arr
    
    pivot = arr[len(arr) // 2]
    left = [x for x in arr if x < pivot]
    middle = [x for x in arr if x == pivot]
    right = [x for x in arr if x > pivot]
    
    return quicksort(left) + middle + quicksort(right)


def analyze_complexity():
    """
    Analyzes the time complexity of the quicksort algorithm.
    Average case: O(n log n)
    Worst case: O(n^2)
    """
    return {
        'average': 'O(n log n)',
        'worst': 'O(n^2)',
        'space': 'O(log n)'
    }


if __name__ == "__main__":
    # Example usage
    test_array = [3, 6, 8, 10, 1, 2, 1]
    sorted_array = quicksort(test_array)
    print(f"Sorted: {sorted_array}")
    
    complexity = analyze_complexity()
    print(f"Complexity: {complexity}")

