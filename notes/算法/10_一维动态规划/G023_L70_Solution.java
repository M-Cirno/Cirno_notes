/*
 * G023 | 70. 爬楼梯 | 简单 | 力扣 Hot 100 · LeetCode 70 · 官方分类「动态规划」
 * https://leetcode.cn/problems/climbing-stairs/
 *
 * 假设你正在爬楼梯。需要 n 阶你才能到达楼顶。
 *
 * 每次你可以爬 1 或 2 个台阶。你有多少种不同的方法可以爬到楼顶呢？
 *
 * 示例 1：
 *
 * 输入：n = 2
 * 输出：2
 * 解释：有两种方法可以爬到楼顶。
 * 1. 1 阶 + 1 阶
 * 2. 2 阶
 *
 * 示例 2：
 *
 * 输入：n = 3
 * 输出：3
 * 解释：有三种方法可以爬到楼顶。
 * 1. 1 阶 + 1 阶 + 1 阶
 * 2. 1 阶 + 2 阶
 * 3. 2 阶 + 1 阶
 *
 * 提示：
 *
 * - 1 <= n <= 45
 */

public class G023_L70_Solution {

    public int climbStairs(int n) {
        return 0;
    }

    public static void main(String[] args) {
        G023_L70_Solution obj = new G023_L70_Solution();
        // 参数取自题面示例 1，可直接改成其它用例
        int n = 2;
        System.out.println("climbStairs = " + obj.climbStairs(n));
    }
}
