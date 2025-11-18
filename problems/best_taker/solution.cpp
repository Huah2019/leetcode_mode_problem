#include <bits/stdc++.h>
using namespace std;

class Solution {
public:
  int best_taker(vector<int> BID, vector<int> ASK) {
    vector<int> candidate_price;
    for (int val : BID) {
      candidate_price.push_back(val);
      candidate_price.push_back(val - 1);
      candidate_price.push_back(val + 1);
    }
    for (int val : ASK) {
      candidate_price.push_back(val);
      candidate_price.push_back(val - 1);
      candidate_price.push_back(val + 1);
    }
    sort(candidate_price.rbegin(), candidate_price.rend());
    sort(BID.begin(), BID.end());
    sort(ASK.begin(), ASK.end());

    int x = BID.size(), y = 0;
    int ans = candidate_price[0];
    for (int price : candidate_price) {
      while (!ASK.empty() && ASK.back() >= price) {
        y++;
        ASK.pop_back();
      }
      while (!BID.empty() && BID.back() > price) {
        x--;
        BID.pop_back();
      }
      if (x > y) {
        ans = price;
      } else {
        break;
      }
    }
    return ans;
  }
};
