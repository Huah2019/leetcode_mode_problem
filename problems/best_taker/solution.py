#!/usr/bin/env python3
"""
Python solution for the best_taker problem
"""

from typing import List


class Solution:
    def best_taker(self, BID: List[int], ASK: List[int]) -> int:
        """
        Find the best taker price
        
        Args:
            BID: List of bid prices
            ASK: List of ask prices
            
        Returns:
            The best taker price
        """
        candidate_price = []
        
        for val in BID:
            candidate_price.extend([val, val - 1, val + 1])
        
        for val in ASK:
            candidate_price.extend([val, val - 1, val + 1])
        
        candidate_price.sort(reverse=True)
        BID_sorted = sorted(BID)
        ASK_sorted = sorted(ASK)
        
        x = len(BID_sorted)
        y = 0
        ans = candidate_price[0]
        
        for price in candidate_price:
            while ASK_sorted and ASK_sorted[-1] >= price:
                y += 1
                ASK_sorted.pop()
            
            while BID_sorted and BID_sorted[-1] > price:
                x -= 1
                BID_sorted.pop()
            
            if x > y:
                ans = price
            else:
                break
        
        return ans


if __name__ == "__main__":
    # Quick test
    sol = Solution()
    BID = [100, 80, 120, 1000]
    ASK = [110, 90, 120]
    print(sol.best_taker(BID, ASK))  # Expected: 110

