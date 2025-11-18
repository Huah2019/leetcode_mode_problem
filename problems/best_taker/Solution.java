import java.util.*;

public class Solution {
    public int best_taker(int[] BID, int[] ASK) {
        List<Integer> candidatePrice = new ArrayList<>();
        
        for (int val : BID) {
            candidatePrice.add(val);
            candidatePrice.add(val - 1);
            candidatePrice.add(val + 1);
        }
        
        for (int val : ASK) {
            candidatePrice.add(val);
            candidatePrice.add(val - 1);
            candidatePrice.add(val + 1);
        }
        
        Collections.sort(candidatePrice, Collections.reverseOrder());
        
        List<Integer> bidList = new ArrayList<>();
        for (int val : BID) bidList.add(val);
        Collections.sort(bidList);
        
        List<Integer> askList = new ArrayList<>();
        for (int val : ASK) askList.add(val);
        Collections.sort(askList);
        
        int x = bidList.size();
        int y = 0;
        int ans = candidatePrice.get(0);
        
        for (int price : candidatePrice) {
            while (!askList.isEmpty() && askList.get(askList.size() - 1) >= price) {
                y++;
                askList.remove(askList.size() - 1);
            }
            
            while (!bidList.isEmpty() && bidList.get(bidList.size() - 1) > price) {
                x--;
                bidList.remove(bidList.size() - 1);
            }
            
            if (x > y) {
                ans = price;
            } else {
                break;
            }
        }
        
        return ans;
    }
    
    public static void main(String[] args) {
        Solution sol = new Solution();
        int[] BID = {100, 80, 120, 1000};
        int[] ASK = {110, 90, 120};
        System.out.println(sol.best_taker(BID, ASK));  // Expected: 110
    }
}

