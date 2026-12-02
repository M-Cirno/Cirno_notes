/*
 * G084 | 322. 零钱兑换 | 中等 | 力扣 Hot 100 · LeetCode 322 · 官方分类「动态规划」
 * https://leetcode.cn/problems/coin-change/
 *
 * 给你一个整数数组 coins ，表示不同面额的硬币；以及一个整数 amount，表示总金额。
 *
 * 计算并返回可以凑成总金额所需的 最少 的硬币个数。如果没有任何一种硬币组合能组成总金额，返回 -1 。
 *
 * 你可以认为每种硬币的数量是无限的。
 *
 * 示例 1：
 *
 * 输入：coins = [1, 2, 5], amount = 11
 * 输出：3
 * 解释：11 = 5 + 5 + 1
 *
 * 示例 2：
 *
 * 输入：coins = [2], amount = 3
 * 输出：-1
 *
 * 示例 3：
 *
 * 输入：coins = [1], amount = 0
 * 输出：0
 *
 * 提示：
 *
 * - 1 <= coins.length <= 12
 * - 1 <= coins[i] <= 2^31 - 1
 * - 0 <= amount <= 10^4
 */

public class G084_L322_Solution {

    public int coinChange(int[] coins, int amount) {
        return 0;
    }

    public static void main(String[] args) {
        G084_L322_Solution obj = new G084_L322_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int[] coins = new int[]{1,2,5};
        int amount = 11;
        System.out.println("coinChange = " + obj.coinChange(coins, amount));
    }
}
