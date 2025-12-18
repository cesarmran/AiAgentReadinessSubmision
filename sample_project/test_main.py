"""
Unit tests for the quicksort implementation.
"""

import unittest
from main import quicksort, analyze_complexity


class TestQuicksort(unittest.TestCase):
    
    def test_basic_sort(self):
        """Test basic sorting functionality."""
        arr = [3, 1, 4, 1, 5, 9, 2, 6]
        result = quicksort(arr)
        self.assertEqual(result, [1, 1, 2, 3, 4, 5, 6, 9])
    
    def test_empty_array(self):
        """Test sorting empty array."""
        result = quicksort([])
        self.assertEqual(result, [])
    
    def test_single_element(self):
        """Test sorting single element array."""
        result = quicksort([42])
        self.assertEqual(result, [42])
    
    def test_already_sorted(self):
        """Test sorting already sorted array."""
        arr = [1, 2, 3, 4, 5]
        result = quicksort(arr)
        self.assertEqual(result, [1, 2, 3, 4, 5])


class TestComplexity(unittest.TestCase):
    
    def test_complexity_analysis(self):
        """Test that complexity analysis returns expected structure."""
        result = analyze_complexity()
        self.assertIn('average', result)
        self.assertIn('worst', result)
        self.assertIn('space', result)


if __name__ == '__main__':
    unittest.main()

